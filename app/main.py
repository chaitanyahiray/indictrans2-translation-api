import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse

from app.config import settings
from app.api.routes import router
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.services.translator import translator
from app.dashboard_html import DASHBOARD_HTML

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DB and Load Model
    logger.info("Starting up IndicTrans2 API...")
    try:
        await connect_to_mongo()
        # Loading the model can take 10-30 seconds
        translator.load()
        logger.info("Startup complete. Ready to serve translations.")
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
        # We don't want the app to start if the model or DB failed
        raise e
        
    yield
    
    # Shutdown: Close DB connection
    logger.info("Shutting down...")
    await close_mongo_connection()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Web Dashboard Pages
@app.get("/", response_class=RedirectResponse, include_in_schema=False)
async def root_redirect():
    return RedirectResponse(url="/admin")

@app.get("/admin", response_class=HTMLResponse, include_in_schema=False)
async def serve_dashboard():
    return HTMLResponse(content=DASHBOARD_HTML)


# Include the API routes
app.include_router(router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

