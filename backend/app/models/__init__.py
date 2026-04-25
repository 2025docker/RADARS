# Models are defined in individual files
# Import them here for convenience
from app.models.owner import Owner
from app.models.vehicle import Vehicle
from app.models.detection import DetectionHistory

__all__ = ["Owner", "Vehicle", "DetectionHistory"]