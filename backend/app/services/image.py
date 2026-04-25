import os
import uuid
import base64
from pathlib import Path
from typing import Optional
import logging
from io import BytesIO
from PIL import Image
import numpy as np
import cv2

from app.config import settings

logger = logging.getLogger(__name__)


def save_base64_image(
    base64_str: str, directory: Path, prefix: str = "img"
) -> Optional[str]:
    """Save base64 image to filesystem and return the path."""
    try:
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        
        img_data = base64.b64decode(base64_str)
        
        filename = f"{prefix}_{uuid.uuid4().hex}.jpg"
        filepath = directory / filename
        
        filepath.write_bytes(img_data)
        
        return str(filepath)
    
    except Exception as e:
        logger.error(f"Error saving base64 image: {e}")
        return None


def save_image_from_array(image: np.ndarray, directory: Path, prefix: str = "img") -> Optional[str]:
    """Save numpy array image to filesystem."""
    try:
        filename = f"{prefix}_{uuid.uuid4().hex}.jpg"
        filepath = directory / filename
        
        if len(image.shape) == 3 and image.shape[2] == 3:
            img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(img_rgb)
        else:
            pil_img = Image.fromarray(image)
        
        pil_img.save(filepath, "JPEG")
        
        return str(filepath)
    
    except Exception as e:
        logger.error(f"Error saving image from array: {e}")
        return None


def get_image_as_base64(filepath: str) -> Optional[str]:
    """Read image file and convert to base64."""
    try:
        with open(filepath, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except Exception as e:
        logger.error(f"Error reading image file: {e}")
        return None


def get_image_url(filepath: str) -> str:
    """Get URL path for stored image."""
    if not filepath:
        return ""
    
    if filepath.startswith('http'):
        return filepath
    
    filename = os.path.basename(filepath)
    
    if 'faces' in filepath:
        return f"/uploads/faces/{filename}"
    elif 'thumbnails' in filepath:
        return f"/uploads/thumbnails/{filename}"
    else:
        return f"/uploads/{filename}"


def delete_image(filepath: str) -> bool:
    """Delete image file."""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
    except Exception as e:
        logger.error(f"Error deleting image: {e}")
        return False


def resize_image(base64_str: str, max_width: int = 800, max_height: int = 600) -> str:
    """Resize image and return as base64."""
    try:
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        
        img_data = base64.b64decode(base64_str)
        img = Image.open(BytesIO(img_data))
        
        img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        
        return base64.b64encode(buffer.getvalue()).decode()
    
    except Exception as e:
        logger.error(f"Error resizing image: {e}")
        return base64_str


def create_thumbnail_from_base64(base64_str: str, size: int = 150) -> Optional[str]:
    """Create thumbnail from base64 image."""
    try:
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        
        img_data = base64.b64decode(base64_str)
        img = Image.open(BytesIO(img_data))
        
        img.thumbnail((size, size), Image.Resampling.LANCZOS)
        
        buffer = BytesIO()
        img.save(buffer, format="JPEG")
        
        return base64.b64encode(buffer.getvalue()).decode()
    
    except Exception as e:
        logger.error(f"Error creating thumbnail: {e}")
        return None