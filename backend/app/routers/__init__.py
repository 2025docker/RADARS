from .detect import router as detect_router
from .owners import router as owners_router
from .history import router as history_router
from .export import router as export_router
from .stats import router as stats_router
from .plates import plates_router
from .check import router as check_router

__all__ = ["detect_router", "owners_router", "history_router", "export_router", "stats_router", "plates_router", "check_router"]