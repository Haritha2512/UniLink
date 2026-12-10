import os
import uuid
import math
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status, UploadFile

from app.db.models import User, Profile, StudyGroup, GroupMember, Post, Resource
from app.schemas.group import (
    GroupCreate,
    GroupResponse,
    GroupSearchResponse,
    PostCreate,
    PostUpdate,
    PostResponse,
    ResourceResponse,
    GroupMemberResponse,
)

RESOURCE_UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "resources")
os.makedirs(RESOURCE_UPLOAD_DIR, exist_ok=True)


async def create_group(
    db: AsyncSession, user: User, data: GroupCreate
) -> GroupResponse:
    group = StudyGroup(
        name=data.name.strip(),
        description=data.description.strip(),
        department=data.department.strip(),
        subject=data.subject.strip(),
        admin_id=user.id,
    )
    db.add(group)
    await db.flush()

    # Automatically add admin as first member with 'admin' role
    admin_member = GroupMember(
        group_id=group.id,
        user_id=user.id,
        role="admin",
    )
    db.add(admin_member)
    await db.flush()

    return GroupResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        department=group.department,
        subject=group.subject,
        admin_id=user.id,
        admin_name=user.name,
        member_count=1,
        is_member=True,
        is_admin=True,
        created_at=group.created_at,
        updated_at=group.updated_at,
    )


async def join_group(db: AsyncSession, user: User, group_id: str) -> GroupResponse:
    result = await db.execute(select(StudyGroup).where(StudyGroup.id == group_id))
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study group not found.")

    # Check if already member
    mem_res = await db.execute(
        select(GroupMember).where(
            and_(GroupMember.group_id == group_id, GroupMember.user_id == user.id)
        )
    )
    if mem_res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are already a member of this group.")

    new_member = GroupMember(group_id=group_id, user_id=user.id, role="member")
    db.add(new_member)
    await db.flush()

    return await get_group_detail(db, user, group_id)


async def leave_group(db: AsyncSession, user: User, group_id: str) -> dict:
    mem_res = await db.execute(
        select(GroupMember).where(
            and_(GroupMember.group_id == group_id, GroupMember.user_id == user.id)
        )
    )
    member = mem_res.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not a member of this group.")

    if member.role == "admin":
        # Check if there are other members
        other_mems = await db.execute(
            select(GroupMember).where(
                and_(GroupMember.group_id == group_id, GroupMember.user_id != user.id)
            )
        )
        others = other_mems.scalars().all()
        if others:
            # Transfer admin to next member
            others[0].role = "admin"

    await db.delete(member)
    await db.flush()
    return {"message": "Successfully left the group."}


async def get_group_detail(db: AsyncSession, user: User, group_id: str) -> GroupResponse:
    stmt = select(StudyGroup).options(selectinload(StudyGroup.admin)).where(StudyGroup.id == group_id)
    res = await db.execute(stmt)
    group = res.scalar_one_or_none()

    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study group not found.")

    # Count members
    cnt_res = await db.execute(
        select(func.count(GroupMember.id)).where(GroupMember.group_id == group_id)
    )
    member_count = cnt_res.scalar() or 0

    # User status
    mem_res = await db.execute(
        select(GroupMember).where(
            and_(GroupMember.group_id == group_id, GroupMember.user_id == user.id)
        )
    )
    member = mem_res.scalar_one_or_none()
    is_member = member is not None
    is_admin = member.role == "admin" if member else False

    return GroupResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        department=group.department,
        subject=group.subject,
        admin_id=group.admin_id,
        admin_name=group.admin.name if group.admin else "Admin",
        member_count=member_count,
        is_member=is_member,
        is_admin=is_admin,
        created_at=group.created_at,
        updated_at=group.updated_at,
    )


async def discover_groups(
    db: AsyncSession,
    user: User,
    department: Optional[str] = None,
    subject: Optional[str] = None,
    query: Optional[str] = None,
    page: int = 1,
    limit: int = 12,
) -> GroupSearchResponse:
    stmt = select(StudyGroup).options(selectinload(StudyGroup.admin))

    if department:
        stmt = stmt.where(StudyGroup.department == department)
    if subject:
        stmt = stmt.where(StudyGroup.subject.ilike(f"%{subject.strip()}%"))
    if query:
        q = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                StudyGroup.name.ilike(q),
                StudyGroup.description.ilike(q),
                StudyGroup.subject.ilike(q),
                StudyGroup.department.ilike(q),
            )
        )

    res = await db.execute(stmt)
    all_groups = res.scalars().all()

    # Get my member group IDs
    my_mems_res = await db.execute(
        select(GroupMember).where(GroupMember.user_id == user.id)
    )
    my_mems = {m.group_id: m.role for m in my_mems_res.scalars().all()}

    items: List[GroupResponse] = []
    for g in all_groups:
        cnt_res = await db.execute(
            select(func.count(GroupMember.id)).where(GroupMember.group_id == g.id)
        )
        cnt = cnt_res.scalar() or 0
        role = my_mems.get(g.id)

        items.append(
            GroupResponse(
                id=g.id,
                name=g.name,
                description=g.description,
                department=g.department,
                subject=g.subject,
                admin_id=g.admin_id,
                admin_name=g.admin.name if g.admin else "Admin",
                member_count=cnt,
                is_member=role is not None,
                is_admin=role == "admin",
                created_at=g.created_at,
                updated_at=g.updated_at,
            )
        )

    total = len(items)
    pages = math.ceil(total / limit) if total > 0 else 1
    offset = (page - 1) * limit
    paginated = items[offset : offset + limit]

    return GroupSearchResponse(items=paginated, total=total, page=page, pages=pages)


async def get_my_groups(db: AsyncSession, user: User) -> List[GroupResponse]:
    my_mems_res = await db.execute(
        select(GroupMember).where(GroupMember.user_id == user.id)
    )
    mems = my_mems_res.scalars().all()
    group_ids = [m.group_id for m in mems]

    if not group_ids:
        return []

    stmt = select(StudyGroup).options(selectinload(StudyGroup.admin)).where(StudyGroup.id.in_(group_ids))
    res = await db.execute(stmt)
    groups = res.scalars().all()

    role_map = {m.group_id: m.role for m in mems}
    items: List[GroupResponse] = []

    for g in groups:
        cnt_res = await db.execute(
            select(func.count(GroupMember.id)).where(GroupMember.group_id == g.id)
        )
        cnt = cnt_res.scalar() or 0
        role = role_map.get(g.id, "member")

        items.append(
            GroupResponse(
                id=g.id,
                name=g.name,
                description=g.description,
                department=g.department,
                subject=g.subject,
                admin_id=g.admin_id,
                admin_name=g.admin.name if g.admin else "Admin",
                member_count=cnt,
                is_member=True,
                is_admin=role == "admin",
                created_at=g.created_at,
                updated_at=g.updated_at,
            )
        )

    return items


# ─── Discussion Feed Posts ───────────────────────────────────────────────────

async def create_post(
    db: AsyncSession, user: User, group_id: str, data: PostCreate
) -> PostResponse:
    # Must be group member
    mem_res = await db.execute(
        select(GroupMember).where(
            and_(GroupMember.group_id == group_id, GroupMember.user_id == user.id)
        )
    )
    if not mem_res.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must join the group before posting in the discussion feed.",
        )

    post = Post(
        group_id=group_id,
        author_id=user.id,
        content=data.content.strip(),
        attachments=data.attachments,
        reactions={},
    )
    db.add(post)
    await db.flush()

    # Load author profile avatar
    prof_res = await db.execute(select(Profile).where(Profile.user_id == user.id))
    prof = prof_res.scalar_one_or_none()

    return PostResponse(
        id=post.id,
        group_id=group_id,
        author_id=user.id,
        author_name=user.name,
        author_avatar=prof.profile_picture_url if prof else None,
        content=post.content,
        attachments=post.attachments,
        reactions={},
        reaction_counts={},
        user_reacted_emoji=None,
        is_mine=True,
        is_edited=False,
        created_at=post.created_at,
    )


async def update_post(
    db: AsyncSession, user: User, group_id: str, post_id: str, data: PostUpdate
) -> PostResponse:
    res = await db.execute(select(Post).options(selectinload(Post.author)).where(Post.id == post_id, Post.group_id == group_id))
    post = res.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    
    if post.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own posts.")

    post.content = data.content.strip()
    if data.attachments is not None:
        post.attachments = data.attachments
    post.is_edited = True

    await db.flush()

    prof_res = await db.execute(select(Profile).where(Profile.user_id == user.id))
    prof = prof_res.scalar_one_or_none()

    reactions_dict: Dict[str, List[str]] = post.reactions or {}
    counts: Dict[str, int] = {emoji: len(u_ids) for emoji, u_ids in reactions_dict.items() if u_ids}
    user_emoji = next((emoji for emoji, u_ids in reactions_dict.items() if user.id in u_ids), None)

    return PostResponse(
        id=post.id,
        group_id=post.group_id,
        author_id=post.author_id,
        author_name=post.author.name if post.author else "Student",
        author_avatar=prof.profile_picture_url if prof else None,
        content=post.content,
        attachments=post.attachments or [],
        reactions=reactions_dict,
        reaction_counts=counts,
        user_reacted_emoji=user_emoji,
        is_edited=post.is_edited,
        created_at=post.created_at,
    )


async def delete_post(db: AsyncSession, user: User, group_id: str, post_id: str) -> dict:
    res = await db.execute(select(Post).where(Post.id == post_id, Post.group_id == group_id))
    post = res.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    
    if post.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own posts.")

    await db.delete(post)
    await db.flush()

    return {"message": "Post deleted successfully."}


async def get_group_posts(
    db: AsyncSession, user: User, group_id: str
) -> List[PostResponse]:
    stmt = (
        select(Post)
        .options(selectinload(Post.author))
        .where(Post.group_id == group_id)
        .order_by(Post.created_at.desc())
    )
    res = await db.execute(stmt)
    posts = res.scalars().all()

    items: List[PostResponse] = []
    for p in posts:
        prof_res = await db.execute(select(Profile).where(Profile.user_id == p.author_id))
        prof = prof_res.scalar_one_or_none()

        reactions_dict: Dict[str, List[str]] = p.reactions or {}
        counts: Dict[str, int] = {emoji: len(u_ids) for emoji, u_ids in reactions_dict.items() if u_ids}

        user_emoji = None
        for emoji, u_ids in reactions_dict.items():
            if user.id in u_ids:
                user_emoji = emoji
                break

        items.append(
            PostResponse(
                id=p.id,
                group_id=p.group_id,
                author_id=p.author_id,
                author_name=p.author.name if p.author else "Student",
                author_avatar=prof.profile_picture_url if prof else None,
                content=p.content,
                attachments=p.attachments or [],
                reactions=reactions_dict,
                reaction_counts=counts,
                user_reacted_emoji=user_emoji,
                is_mine=p.author_id == user.id,
                is_edited=p.is_edited,
                created_at=p.created_at,
            )
        )

    return items


async def toggle_post_reaction(
    db: AsyncSession, user: User, post_id: str, emoji: str
) -> PostResponse:
    res = await db.execute(select(Post).options(selectinload(Post.author)).where(Post.id == post_id))
    post = res.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")

    reactions = dict(post.reactions or {})

    # Remove user's previous reaction if any
    for e, user_ids in reactions.items():
        if user.id in user_ids:
            user_ids.remove(user.id)

    # Toggle reaction for target emoji
    target_users = list(reactions.get(emoji, []))
    if user.id in target_users:
        target_users.remove(user.id)
    else:
        target_users.append(user.id)

    reactions[emoji] = target_users
    post.reactions = reactions
    await db.flush()

    prof_res = await db.execute(select(Profile).where(Profile.user_id == post.author_id))
    prof = prof_res.scalar_one_or_none()

    counts = {e: len(u_ids) for e, u_ids in reactions.items() if u_ids}
    user_emoji = emoji if user.id in reactions.get(emoji, []) else None

    return PostResponse(
        id=post.id,
        group_id=post.group_id,
        author_id=post.author_id,
        author_name=post.author.name if post.author else "Student",
        author_avatar=prof.profile_picture_url if prof else None,
        content=post.content,
        attachments=post.attachments or [],
        reactions=reactions,
        reaction_counts=counts,
        user_reacted_emoji=user_emoji,
        is_mine=post.author_id == user.id,
        is_edited=post.is_edited,
        created_at=post.created_at,
    )


# ─── Notes & Resources ───────────────────────────────────────────────────────

async def upload_group_resource(
    db: AsyncSession, user: User, group_id: str, file: UploadFile, title: str, description: Optional[str] = None
) -> ResourceResponse:
    # Must be group member
    mem_res = await db.execute(
        select(GroupMember).where(
            and_(GroupMember.group_id == group_id, GroupMember.user_id == user.id)
        )
    )
    if not mem_res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Must be a group member to upload resources.")

    contents = await file.read()
    file_size = len(contents)

    if file_size > 20 * 1024 * 1024:  # 20MB limit
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File size exceeds 20MB limit.")

    ext = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else "pdf"
    filename = f"resource_{group_id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(RESOURCE_UPLOAD_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(contents)

    file_url = f"/static/resources/{filename}"

    resource = Resource(
        group_id=group_id,
        uploader_id=user.id,
        title=title.strip() if title else file.filename,
        description=description.strip() if description else None,
        file_url=file_url,
        file_type=ext,
        file_size=file_size,
    )
    db.add(resource)
    await db.flush()

    return ResourceResponse(
        id=resource.id,
        group_id=group_id,
        uploader_id=user.id,
        uploader_name=user.name,
        title=resource.title,
        description=resource.description,
        file_url=resource.file_url,
        file_type=resource.file_type,
        file_size=resource.file_size,
        created_at=resource.created_at,
    )


async def get_group_resources(
    db: AsyncSession, group_id: str
) -> List[ResourceResponse]:
    stmt = (
        select(Resource)
        .options(selectinload(Resource.uploader))
        .where(Resource.group_id == group_id)
        .order_by(Resource.created_at.desc())
    )
    res = await db.execute(stmt)
    resources = res.scalars().all()

    return [
        ResourceResponse(
            id=r.id,
            group_id=r.group_id,
            uploader_id=r.uploader_id,
            uploader_name=r.uploader.name if r.uploader else "Student",
            title=r.title,
            description=r.description,
            file_url=r.file_url,
            file_type=r.file_type,
            file_size=r.file_size,
            created_at=r.created_at,
        )
        for r in resources
    ]


async def get_group_members(
    db: AsyncSession, group_id: str
) -> List[GroupMemberResponse]:
    stmt = (
        select(GroupMember)
        .options(selectinload(GroupMember.user))
        .where(GroupMember.group_id == group_id)
        .order_by(GroupMember.joined_at.asc())
    )
    res = await db.execute(stmt)
    members = res.scalars().all()

    items: List[GroupMemberResponse] = []
    for m in members:
        prof_res = await db.execute(select(Profile).where(Profile.user_id == m.user_id))
        prof = prof_res.scalar_one_or_none()

        items.append(
            GroupMemberResponse(
                user_id=m.user_id,
                name=m.user.name if m.user else "Student",
                email=m.user.email if m.user else "",
                avatar_url=prof.profile_picture_url if prof else None,
                role=m.role,
                joined_at=m.joined_at,
            )
        )

    return items
