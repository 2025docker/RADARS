from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from app.models.detection import DetectionHistory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/stats", tags=["Statistics"])


@router.get("")
async def get_stats(db: Session = Depends(get_db)):
    """Get system statistics."""
    total_owners = db.query(Owner).count()
    total_vehicles = db.query(Vehicle).count()
    total_detections = db.query(DetectionHistory).count()
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_detections = db.query(DetectionHistory).filter(
        DetectionHistory.timestamp >= today_start
    ).count()
    
    return {
        "total_owners": total_owners,
        "total_vehicles": total_vehicles,
        "total_detections": total_detections,
        "today_detections": today_detections
    }