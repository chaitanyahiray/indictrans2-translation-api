import time
import asyncio
import logging
from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from app.schemas.translation import (
    TranslateRequest, TranslateResponse,
    BatchTranslateRequest, BatchTranslateResponse
)
from app.services.translator import translator, _executor
from app.services.cache import get_cached_translation, save_to_cache, save_request_log
from app.config import settings
from app.db.mongodb import db

router = APIRouter()
logger = logging.getLogger(__name__)

# Authentication schemas for Dashboard
class LoginRequest(BaseModel):
    email: str
    password: str

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

async def verify_admin_token(x_admin_token: str = Header(...)):
    if x_admin_token != "chaitanya-secure-admin-token-1536":
        raise HTTPException(status_code=401, detail="Unauthorized dashboard access")
    return x_admin_token

@router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "model_loaded": translator._loaded,
        "device": getattr(translator, "device", "unknown"),
        "version": settings.APP_VERSION
    }

@router.post("/translate", response_model=TranslateResponse)
async def translate(
    req: TranslateRequest,
    api_key: str = Depends(verify_api_key)
):
    t0 = time.time()
    
    # 1. Check cache unless force_refresh is True
    if not req.force_refresh:
        cached = await get_cached_translation(req.text, req.target)
        if cached:
            elapsed = time.time() - t0
            latency_ms = elapsed * 1000
            await save_request_log(req.text, req.source, req.target, cached, True, latency_ms)
            logger.info(f"Cache HIT | {len(req.text)} chars | {elapsed:.3f}s")
            return TranslateResponse(
                translated=cached,
                source=req.source,
                target=req.target,
                cached=True,
                model_version=settings.MODEL_VERSION
            )

    # 2. Translate using the model — run in thread pool so the async event loop is never blocked
    try:
        loop = asyncio.get_event_loop()
        translated = await loop.run_in_executor(
            _executor,
            lambda: translator.translate(req.text, req.source, req.target)
        )
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Translation engine error")
        
    elapsed = time.time() - t0
    latency_ms = elapsed * 1000

    # 3. Save to cache
    await save_to_cache(req.text, req.source, req.target, translated)
    await save_request_log(req.text, req.source, req.target, translated, False, latency_ms)

    logger.info(f"Cache MISS | translated | {len(req.text)} chars | {elapsed:.3f}s")

    return TranslateResponse(
        translated=translated,
        source=req.source,
        target=req.target,
        cached=False,
        model_version=settings.MODEL_VERSION
    )

@router.post("/translate/batch", response_model=BatchTranslateResponse)
async def translate_batch(
    req: BatchTranslateRequest,
    api_key: str = Depends(verify_api_key)
):
    if len(req.texts) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 texts per batch.")

    t_batch_start = time.time()
    results = []

    # --- Step 1: Fan-out ALL cache lookups in parallel (asyncio.gather) ---
    # Sequential lookups add N × ~35ms overhead for N items.
    # Parallel gather collapses that to a single ~35ms round-trip regardless of N.
    hit_results = {}    # index -> cached translated string
    miss_indices = []   # indices that need model inference
    miss_texts = []     # actual texts for those indices

    if not req.force_refresh:
        cache_lookups = await asyncio.gather(
            *[get_cached_translation(text, req.target) for text in req.texts]
        )
        for i, (text, cached) in enumerate(zip(req.texts, cache_lookups)):
            if cached:
                hit_results[i] = cached
            else:
                miss_indices.append(i)
                miss_texts.append(text)
    else:
        miss_indices = list(range(len(req.texts)))
        miss_texts = list(req.texts)

    # --- Step 2: Run ONE batched model forward pass for all cache misses ---
    translated_misses = []
    if miss_texts:
        loop = asyncio.get_event_loop()
        translated_misses = await loop.run_in_executor(
            _executor,
            lambda: translator.translate_batch_native(miss_texts, req.source, req.target)
        )
        # Fan-out all cache saves in parallel too
        await asyncio.gather(
            *[save_to_cache(text, req.source, req.target, translated)
              for text, translated in zip(miss_texts, translated_misses)]
        )

    # --- Step 3: Reassemble results in original order and log ---
    miss_iter = iter(zip(miss_indices, translated_misses))
    next_miss = next(miss_iter, None)

    for i, text in enumerate(req.texts):
        t_item_latency = (time.time() - t_batch_start) * 1000
        if i in hit_results:
            translated = hit_results[i]
            await save_request_log(text, req.source, req.target, translated, True, t_item_latency)
            results.append(TranslateResponse(
                translated=translated, source=req.source,
                target=req.target, cached=True,
                model_version=settings.MODEL_VERSION
            ))
        else:
            # Consume from miss results in order
            _, translated = next_miss
            next_miss = next(miss_iter, None)
            await save_request_log(text, req.source, req.target, translated, False, t_item_latency)
            results.append(TranslateResponse(
                translated=translated, source=req.source,
                target=req.target, cached=False,
                model_version=settings.MODEL_VERSION
            ))

    return BatchTranslateResponse(results=results, total=len(results))

# --- Dashboard & Analytics API Endpoints ---

@router.post("/analytics/login")
async def admin_login(req: LoginRequest):
    if req.email == "chaitanyahiray1536@gmail.com" and req.password == "hello@lib":
        return {
            "status": "success",
            "token": "chaitanya-secure-admin-token-1536"
        }
    raise HTTPException(status_code=401, detail="Invalid email or password credentials")

@router.get("/analytics/stats")
async def get_analytics_stats(admin_token: str = Depends(verify_admin_token)):
    logs_col = db.db["request_logs"]
    cache_col = db.db[settings.COLLECTION_NAME]
    
    total_requests = await logs_col.count_documents({})
    cache_hits = await logs_col.count_documents({"cached": True})
    cache_misses = await logs_col.count_documents({"cached": False})
    
    # Calculate Cache Hit Rate
    hit_rate = (cache_hits / total_requests * 100) if total_requests > 0 else 0.0
    
    # Calculate Average Latency
    pipeline = [
        {"$group": {"_id": None, "avg_latency": {"$avg": "$latency_ms"}}}
    ]
    cursor = logs_col.aggregate(pipeline)
    avg_latency = 0.0
    async for doc in cursor:
        avg_latency = doc.get("avg_latency", 0.0)
        
    # Language distribution (target)
    lang_pipeline = [
        {"$group": {"_id": "$target_lang", "count": {"$sum": 1}}}
    ]
    lang_cursor = logs_col.aggregate(lang_pipeline)
    lang_distribution = {}
    async for doc in lang_cursor:
        lang_distribution[doc["_id"]] = doc["count"]
        
    # Total unique cached records
    total_cached = await cache_col.count_documents({})
    
    return {
        "total_requests": total_requests,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses,
        "cache_hit_rate": round(hit_rate, 2),
        "average_latency_ms": round(avg_latency, 2),
        "total_cached_pairs": total_cached,
        "language_distribution": lang_distribution
    }

@router.get("/analytics/logs")
async def get_analytics_logs(limit: int = 50, admin_token: str = Depends(verify_admin_token)):
    logs_col = db.db["request_logs"]
    
    cursor = logs_col.find().sort("timestamp", -1).limit(limit)
    logs = []
    async for doc in cursor:
        logs.append({
            "original_text": doc["original_text"],
            "source_lang": doc["source_lang"],
            "target_lang": doc["target_lang"],
            "translated_text": doc["translated_text"],
            "cached": doc["cached"],
            "latency_ms": round(doc["latency_ms"], 2),
            "timestamp": doc["timestamp"].isoformat() if "timestamp" in doc else None
        })
    return logs

