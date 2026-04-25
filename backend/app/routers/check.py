from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from app.services.image import get_image_url

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/detect", tags=["Detection"])


@router.get("/check/{plate_number}")
def check_plate(plate_number: str, db: Session = Depends(get_db)):
    """Check if a plate is registered and return owner info."""
    plate = plate_number.strip().upper()
    logger.info(f"Checking plate: {plate}")
    
    vehicle = db.query(Vehicle).filter(Vehicle.plate_number == plate).first()
    
    if vehicle:
        owner = db.query(Owner).filter(Owner.id == vehicle.owner_id).first()
        
        owner_data = None
        if owner:
            face_url = get_image_url(owner.face_image_path) if owner.face_image_path else None
            
            owner_data = {
                "id": owner.id,
                "name": owner.name,
                "face_url": face_url
            }
        
        return {
            "registered": True,
            "plate": plate,
            "owner": owner_data
        }
    
    return {
        "registered": False,
        "plate": plate,
        "owner": None
    }