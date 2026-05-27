from datetime import datetime
from app.db.mongodb import db
from app.config import settings
from typing import Optional

async def get_cached_translation(text: str, target_lang: str) -> Optional[str]:
    """Check MongoDB for existing translation."""
    collection = db.db[settings.COLLECTION_NAME]
    
    result = await collection.find_one({
        "original_text": text,
        "target_lang": target_lang,
        "model_version": settings.MODEL_VERSION
    })

    if result:
        # Increment hit count in the background
        await collection.update_one(
            {"_id": result["_id"]},
            {"$inc": {"hit_count": 1}}
        )
        return result["translated_text"]

    return None

async def save_to_cache(original: str, source_lang: str, target_lang: str, translated: str):
    """Save a new translation to the MongoDB cache."""
    collection = db.db[settings.COLLECTION_NAME]
    
    doc = {
        "original_text": original,
        "source_lang": source_lang,
        "target_lang": target_lang,
        "translated_text": translated,
        "model_version": settings.MODEL_VERSION,
        "created_at": datetime.utcnow(),
        "hit_count": 1
    }
    
    # Upsert to prevent duplicates if force_refresh was used
    await collection.update_one(
        {
            "original_text": original,
            "target_lang": target_lang,
            "model_version": settings.MODEL_VERSION
        },
        {"$set": doc},
        upsert=True
    )

async def save_request_log(original: str, source_lang: str, target_lang: str, translated: str, cached: bool, latency_ms: float):
    """Log the API request metadata for the monitoring dashboard."""
    collection = db.db["request_logs"]
    
    log_doc = {
        "original_text": original,
        "source_lang": source_lang,
        "target_lang": target_lang,
        "translated_text": translated,
        "cached": cached,
        "latency_ms": latency_ms,
        "timestamp": datetime.utcnow()
    }
    
    await collection.insert_one(log_doc)

