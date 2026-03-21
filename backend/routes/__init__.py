# Routes module
from fastapi import APIRouter

from .auth import router as auth_router
from .admin import router as admin_router
from .dashboard import router as dashboard_router
from .requirements import router as requirements_router
from .uat import router as uat_router
from .stakeholders import router as stakeholders_router
from .milestones import router as milestones_router
from .painpoints import router as painpoints_router
from .feedback import router as feedback_router
from .gonogo import router as gonogo_router
from .mappings import router as mappings_router
from .notifications import router as notifications_router
from .calendar import router as calendar_router
from .exports import router as exports_router
from .cloudinary import router as cloudinary_router
from .process_flow import router as process_flow_router
from .quadchart import router as quadchart_router
from .ws import router as ws_router

api_router = APIRouter(prefix="/api")

# Include all route modules
api_router.include_router(auth_router, tags=["auth"])
api_router.include_router(admin_router, tags=["admin"])
api_router.include_router(dashboard_router, tags=["dashboard"])
api_router.include_router(requirements_router, tags=["requirements"])
api_router.include_router(uat_router, tags=["uat"])
api_router.include_router(stakeholders_router, tags=["stakeholders"])
api_router.include_router(milestones_router, tags=["milestones"])
api_router.include_router(painpoints_router, tags=["painpoints"])
api_router.include_router(feedback_router, tags=["feedback"])
api_router.include_router(gonogo_router, tags=["gonogo"])
api_router.include_router(mappings_router, tags=["mappings"])
api_router.include_router(notifications_router, tags=["notifications"])
api_router.include_router(calendar_router, tags=["calendar"])
api_router.include_router(exports_router, tags=["exports"])
api_router.include_router(cloudinary_router, tags=["cloudinary"])
api_router.include_router(process_flow_router, tags=["process-flow"])
api_router.include_router(quadchart_router, tags=["quadchart"])
api_router.include_router(ws_router, tags=["websocket"])


@api_router.get("/")
async def root():
    return {"message": "Product Builder API"}
