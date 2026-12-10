import os
import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status, UploadFile

from app.db.models import User, Profile, Conversation, ConversationParticipant, Message
from app.schemas.chat import (
    MessageCreate,
    MessageUpdate,
    MessageResponse,
    ConversationResponse,
    ParticipantResponse,
)
from app.core.ws_manager import manager

CHAT_UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "chat")
os.makedirs(CHAT_UPLOAD_DIR, exist_ok=True)


async def get_or_create_conversation(
    db: AsyncSession, user: User, target_user_id: Optional[str] = None, group_name: Optional[str] = None, group_participant_ids: Optional[List[str]] = None
) -> ConversationResponse:
    if target_user_id:
        # Check if 1-to-1 conversation already exists
        target_res = await db.execute(select(User).where(User.id == target_user_id))
        target_user = target_res.scalar_one_or_none()
        if not target_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found.")

        # Query existing direct conversation
        stmt = (
            select(Conversation)
            .join(ConversationParticipant)
            .where(
                and_(
                    Conversation.type == "direct",
                    ConversationParticipant.user_id.in_([user.id, target_user_id]),
                )
            )
            .group_by(Conversation.id)
            .having(func.count(ConversationParticipant.id) == 2)
        )
        res = await db.execute(stmt)
        conv = res.scalar_one_or_none()

        if not conv:
            conv = Conversation(type="direct")
            db.add(conv)
            await db.flush()

            past = datetime(2000, 1, 1, tzinfo=timezone.utc)
            p1 = ConversationParticipant(conversation_id=conv.id, user_id=user.id, last_read_at=datetime.now(timezone.utc))
            p2 = ConversationParticipant(conversation_id=conv.id, user_id=target_user_id, last_read_at=past)
            db.add_all([p1, p2])
            await db.flush()

        return await _format_conversation_response(db, conv, user)

    elif group_participant_ids:
        # Group Conversation
        conv = Conversation(type="group", name=group_name or "Study Group Chat")
        db.add(conv)
        await db.flush()

        all_uids = list(set([user.id] + group_participant_ids))
        for uid in all_uids:
            db.add(ConversationParticipant(conversation_id=conv.id, user_id=uid))
        await db.flush()

        return await _format_conversation_response(db, conv, user)

    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Must provide target_user_id or group_participant_ids.")


async def list_my_conversations(db: AsyncSession, user: User) -> List[ConversationResponse]:
    stmt = (
        select(Conversation)
        .join(ConversationParticipant)
        .where(ConversationParticipant.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
    )
    res = await db.execute(stmt)
    convs = res.scalars().all()

    results: List[ConversationResponse] = []
    for conv in convs:
        resp = await _format_conversation_response(db, conv, user)
        results.append(resp)

    return results


async def get_messages(
    db: AsyncSession, user: User, conversation_id: str, limit: int = 50
) -> List[MessageResponse]:
    await _verify_participant(db, conversation_id, user.id)

    stmt = (
        select(Message)
        .options(selectinload(Message.sender))
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .limit(limit)
    )
    res = await db.execute(stmt)
    messages = res.scalars().all()

    # Get sender profiles for avatars
    sender_ids = list({m.sender_id for m in messages})
    prof_res = await db.execute(select(Profile).where(Profile.user_id.in_(sender_ids)))
    profiles = {p.user_id: p for p in prof_res.scalars().all()}

    return [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            sender_id=m.sender_id,
            sender_name=m.sender.name if m.sender else "Student",
            sender_avatar=profiles.get(m.sender_id).profile_picture_url if profiles.get(m.sender_id) else None,
            content=m.content,
            attachments=m.attachments,
            read_at=m.read_at,
            is_mine=m.sender_id == user.id,
            is_edited=m.is_edited,
            created_at=m.created_at,
        )
        for m in messages
    ]


async def send_message(
    db: AsyncSession, user: User, conversation_id: str, data: MessageCreate
) -> MessageResponse:
    participant = await _verify_participant(db, conversation_id, user.id)

    msg = Message(
        conversation_id=conversation_id,
        sender_id=user.id,
        content=data.content.strip(),
        attachments=data.attachments,
        read_at=datetime.now(timezone.utc),
    )
    db.add(msg)

    # Update conversation updated_at and participant last_read_at
    stmt_conv = select(Conversation).where(Conversation.id == conversation_id)
    conv_res = await db.execute(stmt_conv)
    conv = conv_res.scalar_one()
    conv.updated_at = datetime.now(timezone.utc)
    participant.last_read_at = datetime.now(timezone.utc)

    await db.flush()

    prof_res = await db.execute(select(Profile).where(Profile.user_id == user.id))
    prof = prof_res.scalar_one_or_none()

    resp = MessageResponse(
        id=msg.id,
        conversation_id=msg.conversation_id,
        sender_id=msg.sender_id,
        sender_name=user.name,
        sender_avatar=prof.profile_picture_url if prof else None,
        content=msg.content,
        attachments=msg.attachments,
        read_at=msg.read_at,
        is_mine=True,
        created_at=msg.created_at,
    )

    # Broadcast via WebSocket manager
    broadcast_data = {
        "type": "new_message",
        "message": resp.model_dump(mode="json"),
    }
    await manager.broadcast_to_conversation(conversation_id, broadcast_data)

    return resp


async def update_message(
    db: AsyncSession, user: User, conversation_id: str, message_id: str, data: MessageUpdate
) -> MessageResponse:
    participant = await _verify_participant(db, conversation_id, user.id)

    res = await db.execute(select(Message).options(selectinload(Message.sender)).where(Message.id == message_id, Message.conversation_id == conversation_id))
    msg = res.scalar_one_or_none()

    if not msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")
    
    if msg.sender_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own messages.")

    msg.content = data.content.strip()
    if data.attachments is not None:
        msg.attachments = data.attachments
    msg.is_edited = True

    await db.flush()

    prof_res = await db.execute(select(Profile).where(Profile.user_id == user.id))
    prof = prof_res.scalar_one_or_none()

    resp = MessageResponse(
        id=msg.id,
        conversation_id=msg.conversation_id,
        sender_id=msg.sender_id,
        sender_name=user.name,
        sender_avatar=prof.profile_picture_url if prof else None,
        content=msg.content,
        attachments=msg.attachments,
        read_at=msg.read_at,
        is_mine=True,
        is_edited=msg.is_edited,
        created_at=msg.created_at,
    )

    broadcast_data = {
        "type": "message_edit",
        "message": resp.model_dump(mode="json"),
    }
    await manager.broadcast_to_conversation(conversation_id, broadcast_data)

    return resp


async def delete_message(db: AsyncSession, user: User, conversation_id: str, message_id: str) -> dict:
    participant = await _verify_participant(db, conversation_id, user.id)

    res = await db.execute(select(Message).where(Message.id == message_id, Message.conversation_id == conversation_id))
    msg = res.scalar_one_or_none()

    if not msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")
    
    if msg.sender_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own messages.")

    await db.delete(msg)
    await db.flush()

    broadcast_data = {
        "type": "message_delete",
        "message_id": message_id,
    }
    await manager.broadcast_to_conversation(conversation_id, broadcast_data)

    return {"message": "Message deleted successfully."}


async def mark_conversation_read(db: AsyncSession, user: User, conversation_id: str) -> dict:
    participant = await _verify_participant(db, conversation_id, user.id)
    participant.last_read_at = datetime.now(timezone.utc)
    await db.flush()
    return {"message": "Conversation marked as read."}


async def upload_chat_attachment(db: AsyncSession, user: User, file: UploadFile) -> dict:
    contents = await file.read()
    if len(contents) > 15 * 1024 * 1024:  # 15MB limit
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File size exceeds 15MB limit.")

    ext = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else "file"
    filename = f"chat_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(CHAT_UPLOAD_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(contents)

    return {"file_url": f"/static/chat/{filename}"}


# ─── Helper Functions ────────────────────────────────────────────────────────

async def _verify_participant(db: AsyncSession, conversation_id: str, user_id: str) -> ConversationParticipant:
    stmt = select(ConversationParticipant).where(
        and_(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id,
        )
    )
    res = await db.execute(stmt)
    part = res.scalar_one_or_none()
    if not part:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not a participant in this conversation.")
    return part


async def _format_conversation_response(db: AsyncSession, conv: Conversation, current_user: User) -> ConversationResponse:
    # Participants
    parts_res = await db.execute(
        select(ConversationParticipant)
        .options(selectinload(ConversationParticipant.user))
        .where(ConversationParticipant.conversation_id == conv.id)
    )
    participants = parts_res.scalars().all()

    uids = [p.user_id for p in participants]
    profs_res = await db.execute(select(Profile).where(Profile.user_id.in_(uids)))
    profiles = {p.user_id: p for p in profs_res.scalars().all()}

    part_responses: List[ParticipantResponse] = []
    current_last_read = datetime.min.replace(tzinfo=timezone.utc)

    for p in participants:
        if p.user_id == current_user.id:
            current_last_read = p.last_read_at

        prof = profiles.get(p.user_id)
        part_responses.append(
            ParticipantResponse(
                user_id=p.user_id,
                name=p.user.name if p.user else "Student",
                email=p.user.email if p.user else "",
                avatar_url=prof.profile_picture_url if prof else None,
                last_read_at=p.last_read_at,
            )
        )

    # Last message
    last_msg_res = await db.execute(
        select(Message)
        .options(selectinload(Message.sender))
        .where(Message.conversation_id == conv.id)
        .order_by(Message.created_at.desc())
        .limit(1)
    )
    last_msg = last_msg_res.scalar_one_or_none()

    last_msg_resp = None
    if last_msg:
        sender_prof = profiles.get(last_msg.sender_id)
        last_msg_resp = MessageResponse(
            id=last_msg.id,
            conversation_id=last_msg.conversation_id,
            sender_id=last_msg.sender_id,
            sender_name=last_msg.sender.name if last_msg.sender else "Student",
            sender_avatar=sender_prof.profile_picture_url if sender_prof else None,
            content=last_msg.content,
            attachments=last_msg.attachments,
            read_at=last_msg.read_at,
            is_mine=last_msg.sender_id == current_user.id,
            is_edited=last_msg.is_edited,
            created_at=last_msg.created_at,
        )

    # Unread count
    cnt_res = await db.execute(
        select(func.count(Message.id)).where(
            and_(
                Message.conversation_id == conv.id,
                Message.sender_id != current_user.id,
                Message.created_at > current_last_read,
            )
        )
    )
    unread_count = cnt_res.scalar() or 0

    return ConversationResponse(
        id=conv.id,
        type=conv.type,
        name=conv.name,
        participants=part_responses,
        unread_count=unread_count,
        last_message=last_msg_resp,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
    )
