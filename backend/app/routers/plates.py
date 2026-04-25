from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from typing import Optional
import logging

logger = logging.getLogger(__name__)

plates_router = APIRouter(prefix="/api/plates", tags=["plates"])


@plates_router.get("")
def list_plates(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    logger.info(f"List plates: page={page}, limit={limit}, search={search}")
    
    query = db.query(Vehicle).join(Owner)
    
    if search:
        query = query.filter(
            or_(
                Vehicle.plate_number.ilike(f"%{search}%"),
                Owner.name.ilike(f"%{search}%")
            )
        )
    
    total = query.count()
    
    offset = (page - 1) * limit
    vehicles = query.order_by(Vehicle.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "items": [
            {
                "id": v.id,
                "plate_number": v.plate_number,
                "owner_name": v.owner.name if v.owner else "Unknown",
                "owner_phone": v.phone,
                "created_at": v.created_at.isoformat() if v.created_at else None,
            }
            for v in vehicles
        ],
        "total": total,
        "page": page,
        "limit": limit,
    }


@plates_router.delete("/{plate_id}")
def delete_plate(plate_id: int, db: Session = Depends(get_db)):
    logger.info(f"Delete plate: {plate_id}")
    
    vehicle = db.query(Vehicle).filter(Vehicle.id == plate_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Plate not found")
    
    db.delete(vehicle)
    db.commit()
    
    return {"message": "Plate deleted successfully"}