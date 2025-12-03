from .health import router as health_router
from .metrics import router as metrics_router
from .example import router as example_router

__all__ = [
    "health_router",
    "metrics_router",
    "example_router",
]

