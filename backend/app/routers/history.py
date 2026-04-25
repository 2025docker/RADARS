from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import logging

from app.database import get_db
from app.schemas.detection import DetectionHistoryResponse
from app.models.detection import DetectionHistory
from app.services.image import get_image_url

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/history", tags=["History"])


@router.get("")
async def get_history(
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    plate: Optional[str] = Query(None, description="Filter by plate number"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get detection history with filters and pagination."""
    query = db.query(DetectionHistory)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(DetectionHistory.timestamp >= start)
        except ValueError:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = end.replace(hour=23, minute=59, second=59)
            query = query.filter(DetectionHistory.timestamp <= end)
        except ValueError:
            pass
    
    if plate:
        query = query.filter(DetectionHistory.plate_number.ilike(f"%{plate}%"))
    
    total = query.count()
    
    history = (
        query.order_by(DetectionHistory.timestamp.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    
    items = []
    for h in history:
        items.append({
            "id": h.id,
            "plate_number": h.plate_number,
            "owner_id": h.owner_id,
            "owner_name": h.owner_name or "Unknown",
            "face_url": get_image_url(h.face_thumbnail_path) if h.face_thumbnail_path else None,
            "timestamp": h.timestamp.isoformat() if h.timestamp else None,
            "confidence": h.confidence
        })
    
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }


@router.get("/{history_id}")
async def get_history_item(history_id: int, db: Session = Depends(get_db)):
    """Get specific history item."""
    history = db.query(DetectionHistory).filter(DetectionHistory.id == history_id).first()
    
    if not history:
        return {"error": "History not found"}
    
    return {
        "id": history.id,
        "plate_number": history.plate_number,
        "owner_id": history.owner_id,
        "owner_name": history.owner_name or "Unknown",
        "face_url": get_image_url(history.face_thumbnail_path) if history.face_thumbnail_path else None,
        "timestamp": history.timestamp.isoformat() if history.timestamp else None,
        "confidence": history.confidence
    }