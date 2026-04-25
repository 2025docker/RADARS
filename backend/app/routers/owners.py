from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db
from app.schemas.owner import OwnerResponse, OwnerWithVehicles
from app.schemas.vehicle import VehicleResponse
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from app.services.image import get_image_url
from app.schemas.detection import PaginationParams

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/owners", tags=["Owners"])


@router.get("", response_model=dict)
async def get_owners(
    search: Optional[str] = Query(None, description="Search by name"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all owners with pagination."""
    query = db.query(Owner)
    
    if search:
        query = query.filter(Owner.name.ilike(f"%{search}%"))
    
    total = query.count()
    
    owners = query.offset((page - 1) * limit).limit(limit).all()
    
    items = []
    for owner in owners:
        items.append({
            "id": owner.id,
            "name": owner.name,
            "face_url": get_image_url(owner.face_image_path) if owner.face_image_path else None,
            "created_at": owner.created_at.isoformat() if owner.created_at else None,
            "vehicles_count": len(owner.vehicles) if owner.vehicles else 0
        })
    
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }


@router.get("/{owner_id}", response_model=OwnerWithVehicles)
async def get_owner(owner_id: int, db: Session = Depends(get_db)):
    """Get owner by ID with vehicles."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    vehicles = db.query(Vehicle).filter(Vehicle.owner_id == owner_id).all()
    
    return {
        "id": owner.id,
        "name": owner.name,
        "face_image_url": get_image_url(owner.face_image_path) if owner.face_image_path else None,
        "created_at": owner.created_at,
        "vehicles": [
            {
                "id": v.id,
                "plate_number": v.plate_number,
                "created_at": v.created_at
            }
            for v in vehicles
        ]
    }


@router.delete("/{owner_id}")
async def delete_owner(owner_id: int, db: Session = Depends(get_db)):
    """Delete owner and associated data."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    db.query(Vehicle).filter(Vehicle.owner_id == owner_id).delete()
    db.delete(owner)
    db.commit()
    
    return {"success": True, "message": "Owner deleted successfully"}