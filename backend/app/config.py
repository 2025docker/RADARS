import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
FACE_UPLOAD_DIR = UPLOAD_DIR / "faces"
THUMBNAIL_DIR = UPLOAD_DIR / "thumbnails"

for directory in [UPLOAD_DIR, FACE_UPLOAD_DIR, THUMBNAIL_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

class Settings:
    DATABASE_URL: str = "sqlite:///./radars.db"
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    DEBUG: bool = True
    CORS_ORIGINS: list = ["*"]
    
    UPLOAD_DIR: Path = UPLOAD_DIR
    FACE_UPLOAD_DIR: Path = FACE_UPLOAD_DIR
    THUMBNAIL_DIR: Path = THUMBNAIL_DIR
    
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024
    
    ALPR_CONFIDENCE_THRESHOLD: float = 0.6
    
settings = Settings()