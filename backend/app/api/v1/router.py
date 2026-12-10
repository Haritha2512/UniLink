from fastapi import APIRouter
from app.api.v1.endpoints import auth, profile, partners, connections, groups, events, marketplace, chat, notification, admin

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(partners.router)
api_router.include_router(connections.router)
api_router.include_router(groups.router)
api_router.include_router(events.router)
api_router.include_router(marketplace.router)
api_router.include_router(chat.router)
api_router.include_router(notification.router)
api_router.include_router(admin.router)
