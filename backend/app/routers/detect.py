from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db
from app.schemas.detect import DetectionRequest, DetectionResponse, RegisterRequest
from app.schemas.detection import DetectionHistoryCreate
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from app.models.detection import DetectionHistory
from app.services.alpr import detect_license_plate, base64_to_image
from app.services.image import save_base64_image, get_image_url
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Detection"])


@router.post("/detect", response_model=DetectionResponse)
async def detect_plate(request: DetectionRequest, db: Session = Depends(get_db)):
    """Detect license plate from image."""
    try:
        logger.info("Received detection request")
        
        image = base64_to_image(request.image)
        
        if image is None:
            logger.error("Failed to convert image from base64")
            raise HTTPException(status_code=400, detail="Invalid image data")
        
        h, w = image.shape[:2]
        logger.info(f"Image converted successfully: {w}x{h}")
        
        plate_text, confidence = detect_license_plate(image)
        
        logger.info(f"Detection result: plate={plate_text}, confidence={confidence}")
        
        if not plate_text:
            return DetectionResponse(
                detected=False,
                plate=None,
                confidence=0.0,
                registered=False,
                owner=None
            )
        
        vehicle = db.query(Vehicle).filter(Vehicle.plate_number == plate_text).first()
        
        if vehicle:
            owner = db.query(Owner).filter(Owner.id == vehicle.owner_id).first()
            
            logger.info(f"Vehicle found: {vehicle.plate_number}, owner: {owner}")
            
            face_url = None
            if owner and owner.face_image_path:
                face_url = get_image_url(owner.face_image_path)
                logger.info(f"Face URL: {face_url}, path: {owner.face_image_path}")
            
            history = DetectionHistory(
                plate_number=plate_text,
                owner_id=owner.id if owner else None,
                owner_name=owner.name if owner else "Unknown",
                face_thumbnail_path=owner.face_image_path if owner and owner.face_image_path else None,
                confidence=confidence
            )
            db.add(history)
            db.commit()
            
            owner_data = {
                "id": owner.id,
                "name": owner.name,
                "face_url": face_url
            }
            
            logger.info(f"Returning owner_data: {owner_data}")
            
            return DetectionResponse(
                detected=True,
                plate=plate_text,
                confidence=confidence,
                registered=True,
                owner=owner_data
            )
        
        logger.info(f"Vehicle NOT found for: {plate_text}")
        
        history = DetectionHistory(
            plate_number=plate_text,
            owner_id=None,
            owner_name=None,
            confidence=confidence
        )
        db.add(history)
        db.commit()
        
        return DetectionResponse(
            detected=True,
            plate=plate_text,
            confidence=confidence,
            registered=False,
            owner=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting plate: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/owners/register")
async def register_owner_vehicle(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register new owner and vehicle."""
    try:
        existing_vehicle = db.query(Vehicle).filter(
            Vehicle.plate_number == request.plate_number
        ).first()
        
        if existing_vehicle:
            raise HTTPException(
                status_code=400,
                detail=f"Plate number {request.plate_number} is already registered"
            )
        
        face_image_path = None
        if request.face_image:
            face_image_path = save_base64_image(
                request.face_image,
                settings.FACE_UPLOAD_DIR,
                prefix="face"
            )
        
        owner = Owner(
            name=request.owner_name,
            face_image_path=face_image_path
        )
        db.add(owner)
        db.flush()
        
        vehicle = Vehicle(
            plate_number=request.plate_number,
            owner_id=owner.id
        )
        db.add(vehicle)
        db.commit()
        db.refresh(owner)
        
        return {
            "success": True,
            "message": "Vehicle registered successfully",
            "owner_id": owner.id,
            "vehicle_id": vehicle.id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error registering owner: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/detect/test")
async def test_detection():
    """Test endpoint for detection."""
    return {"status": "ok", "message": "Detection service is running"}


@router.post("/detect/file")
async def detect_plate_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Detect license plate from uploaded file (for testing)."""
    try:
        contents = await file.read()
        import base64
        b64 = base64.b64encode(contents).decode()
        image = base64_to_image(b64)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image data")
        
        plate_text, confidence = detect_license_plate(image)
        
        return {
            "detected": plate_text is not None,
            "plate": plate_text,
            "confidence": confidence
        }
    
    except Exception as e:
        logger.error(f"Error detecting plate from file: {e}")
        raise HTTPException(status_code=500, detail=str(e))