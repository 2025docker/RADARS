from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import init_db
from app.routers import detect_router, owners_router, history_router, export_router, stats_router, plates_router, check_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up RADARS Backend...")
    init_db()
    logger.info("Database initialized")
    yield
    logger.info("Shutting down RADARS Backend...")


app = FastAPI(
    title="RADARS API",
    description="Real-time Automatic Detection and Recognition System",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detect_router)
app.include_router(owners_router)
app.include_router(history_router)
app.include_router(export_router)
app.include_router(stats_router)
app.include_router(plates_router)
app.include_router(check_router)

app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")


@app.get("/")
async def root():
    return {
        "name": "RADARS API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}