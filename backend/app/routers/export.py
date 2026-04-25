from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import logging

from app.database import get_db
from app.models.detection import DetectionHistory
from app.services.export import export_to_excel, export_to_pdf

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["Export"])


@router.get("/excel")
async def export_excel(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Export detection history to Excel."""
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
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
        
        history = query.order_by(DetectionHistory.timestamp.desc()).all()
        
        data = []
        for h in history:
            data.append({
                "timestamp": h.timestamp.strftime("%Y-%m-%d %H:%M:%S") if h.timestamp else "N/A",
                "plate_number": h.plate_number,
                "owner_name": h.owner_name or "Unknown",
                "confidence": h.confidence
            })
        
        excel_data = export_to_excel(data, start_date, end_date)
        
        filename = f"detection_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            iter([excel_data]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    finally:
        db.close()


@router.get("/pdf")
async def export_pdf(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Export detection history to PDF."""
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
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
        
        history = query.order_by(DetectionHistory.timestamp.desc()).all()
        
        data = []
        for h in history:
            data.append({
                "timestamp": h.timestamp.strftime("%Y-%m-%d %H:%M:%S") if h.timestamp else "N/A",
                "plate_number": h.plate_number,
                "owner_name": h.owner_name or "Unknown",
                "confidence": h.confidence
            })
        
        pdf_data = export_to_pdf(data, start_date, end_date)
        
        filename = f"detection_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return StreamingResponse(
            iter([pdf_data]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    finally:
        db.close()