import json
from typing import Annotated, Optional, List
from fastapi import (
    APIRouter,
    Depends,
    WebSocket,
    WebSocketDisconnect,
    UploadFile,
    File,
    Query,
    status,
    HTTPException,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser, get_current_user_from_token
from app.schemas.chat import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageUpdate,
    MessageResponse,
)
from app.services import chat as chat_service
from app.core.ws_manager import manager

router = APIRouter(prefix="/chat", tags=["Realtime Messaging"])


@router.post("/conversations", response_model=ConversationResponse, status_code=200)
async def get_or_create_conversation(
    data: ConversationCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get existing or create a new 1-on-1 or group conversation."""
    return await chat_service.get_or_create_conversation(
        db, current_user, target_user_id=data.participant_user_id, group_name=data.name, group_participant_ids=data.participant_ids
    )


@router.get("/conversations", response_model=List[ConversationResponse], status_code=200)
async def list_my_conversations(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """List all active conversations for the current student with unread badges."""
    return await chat_service.list_my_conversations(db, current_user)


@router.get("/conversations/{id}/messages", response_model=List[MessageResponse], status_code=200)
async def get_messages(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=100),
):
    """Get message history for a conversation room."""
    return await chat_service.get_messages(db, current_user, id, limit=limit)


@router.post("/conversations/{id}/messages", response_model=MessageResponse, status_code=201)
async def send_message_rest(
    id: str,
    data: MessageCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Send message via REST API endpoint."""
    return await chat_service.send_message(db, current_user, id, data)


@router.put("/conversations/{id}/messages/{message_id}", response_model=MessageResponse, status_code=200)
async def update_message(
    id: str,
    message_id: str,
    data: MessageUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update a sent message."""
    return await chat_service.update_message(db, current_user, id, message_id, data)


@router.delete("/conversations/{id}/messages/{message_id}", status_code=200)
async def delete_message(
    id: str,
    message_id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a sent message."""
    return await chat_service.delete_message(db, current_user, id, message_id)


@router.post("/conversations/{id}/read", status_code=200)
async def mark_conversation_read(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Mark conversation as read."""
    return await chat_service.mark_conversation_read(db, current_user, id)


@router.post("/upload", status_code=200)
async def upload_chat_attachment(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
):
    """Upload media file attachment for chat message."""
    return await chat_service.upload_chat_attachment(db, current_user, file)


# ─── WebSocket Endpoint ───────────────────────────────────────────────────────

@router.websocket("/ws/{conversation_id}")
async def chat_websocket(
    websocket: WebSocket,
    conversation_id: str,
    token: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """WebSocket connection handler for real-time chat room."""
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        user = await get_current_user_from_token(token, db)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        await chat_service._verify_participant(db, conversation_id, user.id)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(conversation_id, user.id, websocket)

    try:
        while True:
            data_text = await websocket.receive_text()
            try:
                payload = json.loads(data_text)
                msg_type = payload.get("type")

                if msg_type == "message":
                    content = payload.get("content", "")
                    attachments = payload.get("attachments", [])
                    if content or attachments:
                        data = MessageCreate(content=content, attachments=attachments)
                        await chat_service.send_message(db, user, conversation_id, data)

                elif msg_type == "message_edit":
                    message_id = payload.get("message_id")
                    content = payload.get("content", "")
                    attachments = payload.get("attachments", None)
                    if message_id and content:
                        data = MessageUpdate(content=content, attachments=attachments)
                        await chat_service.update_message(db, user, conversation_id, message_id, data)

                elif msg_type == "message_delete":
                    message_id = payload.get("message_id")
                    if message_id:
                        await chat_service.delete_message(db, user, conversation_id, message_id)

                elif msg_type == "typing":
                    is_typing = payload.get("is_typing", True)
                    typing_payload = {
                        "type": "typing",
                        "user_id": user.id,
                        "user_name": user.name,
                        "is_typing": is_typing,
                    }
                    await manager.broadcast_to_conversation(conversation_id, typing_payload)

            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(conversation_id, user.id, websocket)
