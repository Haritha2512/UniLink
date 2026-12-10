from typing import Annotated, List, Dict
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.partner import (
    ConnectionRequest,
    ConnectionRespondRequest,
    ConnectionItemResponse,
)
from app.services import partner as partner_service

router = APIRouter(prefix="/connections", tags=["Peer Connections"])


@router.post("/request", status_code=201)
async def request_connection(
    data: ConnectionRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Send a study partner connection request to another student."""
    conn = await partner_service.send_connection_request(
        db, sender_id=current_user.id, receiver_id=data.receiver_id
    )
    return {"message": "Connection request sent successfully.", "connection_id": conn.id, "status": conn.status}


@router.put("/{connection_id}/respond", status_code=200)
async def respond_connection(
    connection_id: str,
    data: ConnectionRespondRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Accept or reject an incoming connection request."""
    conn = await partner_service.respond_to_connection_request(
        db, user_id=current_user.id, connection_id=connection_id, new_status=data.status
    )
    return {"message": f"Connection request {data.status}.", "connection_id": conn.id, "status": conn.status}


@router.get("/my", response_model=List[ConnectionItemResponse], status_code=200)
async def get_my_connections(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get list of active accepted study partner connections."""
    return await partner_service.get_my_accepted_connections(db, user_id=current_user.id)


@router.get("/pending", response_model=Dict[str, List[ConnectionItemResponse]], status_code=200)
async def get_pending_requests(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get incoming and outgoing pending connection requests."""
    return await partner_service.get_pending_connection_requests(db, user_id=current_user.id)
