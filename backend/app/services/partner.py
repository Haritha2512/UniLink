import math
from typing import Optional, List, Dict, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func, String, cast
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.db.models import User, Profile, Connection
from app.schemas.partner import (
    PartnerCardResponse,
    PartnerSearchResponse,
    ConnectionItemResponse,
)


def calculate_jaccard_similarity(list1: List[str], list2: List[str]) -> float:
    """Calculate Jaccard similarity index between two string lists."""
    set1 = set(s.lower().strip() for s in (list1 or []))
    set2 = set(s.lower().strip() for s in (list2 or []))
    if not set1 or not set2:
        return 0.0
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union if union > 0 else 0.0


def compute_match_score(my_profile: Optional[Profile], candidate_profile: Profile) -> Tuple[int, List[str], List[str]]:
    """
    Computes match percentage (0-100%) and overlapping skills & subjects.
    """
    if not my_profile:
        return 0, [], []

    my_skills = [s.lower().strip() for s in (my_profile.skills or [])]
    cand_skills = [s.lower().strip() for s in (candidate_profile.skills or [])]
    skill_overlap = list(set(s for s in (candidate_profile.skills or []) if s.lower().strip() in my_skills))

    my_subs = [s.lower().strip() for s in (my_profile.subjects or [])]
    cand_subs = [s.lower().strip() for s in (candidate_profile.subjects or [])]
    sub_overlap = list(set(s for s in (candidate_profile.subjects or []) if s.lower().strip() in my_subs))

    my_interests = [s.lower().strip() for s in (my_profile.academic_interests or [])]
    cand_interests = [s.lower().strip() for s in (candidate_profile.academic_interests or [])]

    # Similarities
    skill_sim = calculate_jaccard_similarity(my_skills, cand_skills)
    sub_sim = calculate_jaccard_similarity(my_subs, cand_subs)
    int_sim = calculate_jaccard_similarity(my_interests, cand_interests)

    # Department bonus (10%)
    dept_bonus = 0.10 if my_profile.department == candidate_profile.department else 0.0
    
    # Year bonus (up to 5%)
    year_diff = abs(my_profile.year_of_study - candidate_profile.year_of_study)
    year_bonus = 0.05 if year_diff == 0 else (0.02 if year_diff == 1 else 0.0)

    # Complementary Match (15%) - I want to learn what they know, or they want to learn what I know.
    comp_bonus = 0.0
    if my_interests and cand_skills:
        if any(i in cand_skills for i in my_interests):
            comp_bonus += 0.075
    if cand_interests and my_skills:
        if any(i in my_skills for i in cand_interests):
            comp_bonus += 0.075

    # True Weighted similarity formula
    # Skills (35%), Subjects (25%), Interests (10%), Comp (15%), Dept/Year (15%)
    raw_score = (skill_sim * 0.35) + (sub_sim * 0.25) + (int_sim * 0.10) + comp_bonus + dept_bonus + year_bonus
    
    final_percentage = min(100, max(0, int(raw_score * 100)))

    return final_percentage, skill_overlap, sub_overlap


async def get_user_connections_map(db: AsyncSession, user_id: str) -> Dict[str, Tuple[str, str]]:
    """
    Map of other_user_id -> (connection_status, connection_id)
    Statuses: "pending_sent", "pending_received", "accepted", "rejected"
    """
    result = await db.execute(
        select(Connection).where(
            or_(Connection.sender_id == user_id, Connection.receiver_id == user_id)
        )
    )
    connections = result.scalars().all()

    conn_map = {}
    for c in connections:
        if c.sender_id == user_id:
            other_id = c.receiver_id
            st = "pending_sent" if c.status == "pending" else c.status
        else:
            other_id = c.sender_id
            st = "pending_received" if c.status == "pending" else c.status
        conn_map[other_id] = (st, c.id)

    return conn_map


async def search_study_partners(
    db: AsyncSession,
    current_user_id: str,
    department: Optional[str] = None,
    year_of_study: Optional[int] = None,
    subject: Optional[str] = None,
    skill: Optional[str] = None,
    query: Optional[str] = None,
    page: int = 1,
    limit: int = 12,
) -> PartnerSearchResponse:
    # Get current user's profile
    my_user_res = await db.execute(
        select(User).options(selectinload(User.profile)).where(User.id == current_user_id)
    )
    my_user = my_user_res.scalar_one_or_none()
    my_profile = my_user.profile if my_user else None

    # Connection map
    conn_map = await get_user_connections_map(db, current_user_id)

    # Base query for candidate users with profile
    stmt = (
        select(User)
        .join(Profile, User.id == Profile.user_id)
        .options(selectinload(User.profile))
        .where(User.id != current_user_id)
        .where(User.is_active == True)
        .where(User.is_verified == True)
    )

    # Apply filters
    if department:
        stmt = stmt.where(Profile.department == department)
    if year_of_study:
        stmt = stmt.where(Profile.year_of_study == year_of_study)
    if query:
        q = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                User.name.ilike(q),
                Profile.department.ilike(q),
                Profile.bio.ilike(q),
                cast(Profile.skills, String).ilike(q),
                cast(Profile.subjects, String).ilike(q),
                cast(Profile.academic_interests, String).ilike(q),
            )
        )

    result = await db.execute(stmt)
    candidate_users = result.scalars().all()

    # Post-filter in Python for JSON array fields if specified
    if subject:
        candidate_users = [
            u for u in candidate_users
            if u.profile and any(subject.lower() in s.lower() for s in (u.profile.subjects or []))
        ]
    if skill:
        candidate_users = [
            u for u in candidate_users
            if u.profile and any(skill.lower() in sk.lower() for sk in (u.profile.skills or []))
        ]

    # Calculate match scores and build cards
    cards: List[PartnerCardResponse] = []
    for u in candidate_users:
        if not u.profile:
            continue
        p = u.profile
        score, skill_ov, sub_ov = compute_match_score(my_profile, p)
        conn_st, conn_id = conn_map.get(u.id, ("none", None))

        cards.append(
            PartnerCardResponse(
                id=u.id,
                name=u.name,
                email=u.email,
                profile_picture_url=p.profile_picture_url,
                department=p.department,
                year_of_study=p.year_of_study,
                bio=p.bio,
                subjects=p.subjects or [],
                academic_interests=p.academic_interests or [],
                skills=p.skills or [],
                career_interests=p.career_interests or [],
                availability=p.availability or {},
                match_percentage=score,
                overlapping_skills=skill_ov,
                overlapping_subjects=sub_ov,
                connection_status=conn_st,
                connection_id=conn_id,
            )
        )

    # Sort by match percentage descending
    cards.sort(key=lambda x: x.match_percentage, reverse=True)

    # Pagination
    total = len(cards)
    pages = math.ceil(total / limit) if total > 0 else 1
    offset = (page - 1) * limit
    paginated_items = cards[offset : offset + limit]

    return PartnerSearchResponse(
        items=paginated_items,
        total=total,
        page=page,
        pages=pages,
    )


# ─── Connection Lifecycle Services ───────────────────────────────────────────

async def send_connection_request(
    db: AsyncSession, sender_id: str, receiver_id: str
) -> Connection:
    if sender_id == receiver_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot send a connection request to yourself.",
        )

    # Check receiver exists
    rec_res = await db.execute(select(User).where(User.id == receiver_id))
    if not rec_res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target student not found.")

    # Check existing connection
    existing_res = await db.execute(
        select(Connection).where(
            or_(
                and_(Connection.sender_id == sender_id, Connection.receiver_id == receiver_id),
                and_(Connection.sender_id == receiver_id, Connection.receiver_id == sender_id),
            )
        )
    )
    existing = existing_res.scalar_one_or_none()

    if existing:
        if existing.status == "accepted":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already connected.")
        if existing.status == "pending":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Connection request already pending.")
        if existing.status == "rejected":
            # Allow re-requesting
            existing.sender_id = sender_id
            existing.receiver_id = receiver_id
            existing.status = "pending"
            await db.flush()
            return existing

    conn = Connection(sender_id=sender_id, receiver_id=receiver_id, status="pending")
    db.add(conn)
    await db.flush()
    return conn


async def respond_to_connection_request(
    db: AsyncSession, user_id: str, connection_id: str, new_status: str
) -> Connection:
    if new_status not in ["accepted", "rejected"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status must be 'accepted' or 'rejected'.")

    result = await db.execute(select(Connection).where(Connection.id == connection_id))
    conn = result.scalar_one_or_none()

    if not conn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection request not found.")

    # User must be the receiver to accept/reject
    if conn.receiver_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the recipient can respond to this request.")

    conn.status = new_status
    await db.flush()
    return conn


async def get_my_accepted_connections(
    db: AsyncSession, user_id: str
) -> List[ConnectionItemResponse]:
    stmt = (
        select(Connection)
        .where(
            and_(
                or_(Connection.sender_id == user_id, Connection.receiver_id == user_id),
                Connection.status == "accepted",
            )
        )
    )
    res = await db.execute(stmt)
    connections = res.scalars().all()

    items: List[ConnectionItemResponse] = []
    my_profile_res = await db.execute(select(User).options(selectinload(User.profile)).where(User.id == user_id))
    my_profile = my_profile_res.scalar_one_or_none().profile if my_profile_res else None

    for c in connections:
        other_id = c.receiver_id if c.sender_id == user_id else c.sender_id
        other_user_res = await db.execute(
            select(User).options(selectinload(User.profile)).where(User.id == other_id)
        )
        other_u = other_user_res.scalar_one_or_none()
        if not other_u or not other_u.profile:
            continue

        p = other_u.profile
        score, skill_ov, sub_ov = compute_match_score(my_profile, p)

        card = PartnerCardResponse(
            id=other_u.id,
            name=other_u.name,
            email=other_u.email,
            profile_picture_url=p.profile_picture_url,
            department=p.department,
            year_of_study=p.year_of_study,
            bio=p.bio,
            subjects=p.subjects or [],
            academic_interests=p.academic_interests or [],
            skills=p.skills or [],
            career_interests=p.career_interests or [],
            availability=p.availability or {},
            match_percentage=score,
            overlapping_skills=skill_ov,
            overlapping_subjects=sub_ov,
            connection_status="accepted",
            connection_id=c.id,
        )

        items.append(
            ConnectionItemResponse(
                id=c.id,
                status=c.status,
                created_at=c.created_at,
                other_user=card,
            )
        )

    return items


async def get_pending_connection_requests(
    db: AsyncSession, user_id: str
) -> Dict[str, List[ConnectionItemResponse]]:
    """
    Returns {"incoming": [...], "outgoing": [...]}
    """
    # Incoming
    inc_res = await db.execute(
        select(Connection).where(
            and_(Connection.receiver_id == user_id, Connection.status == "pending")
        )
    )
    incoming = inc_res.scalars().all()

    # Outgoing
    out_res = await db.execute(
        select(Connection).where(
            and_(Connection.sender_id == user_id, Connection.status == "pending")
        )
    )
    outgoing = out_res.scalars().all()

    my_profile_res = await db.execute(select(User).options(selectinload(User.profile)).where(User.id == user_id))
    my_profile = my_profile_res.scalar_one_or_none().profile if my_profile_res else None

    async def build_item(c: Connection, other_id: str, conn_st: str) -> Optional[ConnectionItemResponse]:
        other_u_res = await db.execute(select(User).options(selectinload(User.profile)).where(User.id == other_id))
        other_u = other_u_res.scalar_one_or_none()
        if not other_u or not other_u.profile:
            return None
        p = other_u.profile
        score, skill_ov, sub_ov = compute_match_score(my_profile, p)
        card = PartnerCardResponse(
            id=other_u.id,
            name=other_u.name,
            email=other_u.email,
            profile_picture_url=p.profile_picture_url,
            department=p.department,
            year_of_study=p.year_of_study,
            bio=p.bio,
            subjects=p.subjects or [],
            academic_interests=p.academic_interests or [],
            skills=p.skills or [],
            career_interests=p.career_interests or [],
            availability=p.availability or {},
            match_percentage=score,
            overlapping_skills=skill_ov,
            overlapping_subjects=sub_ov,
            connection_status=conn_st,
            connection_id=c.id,
        )
        return ConnectionItemResponse(id=c.id, status=c.status, created_at=c.created_at, other_user=card)

    inc_list = []
    for c in incoming:
        item = await build_item(c, c.sender_id, "pending_received")
        if item:
            inc_list.append(item)

    out_list = []
    for c in outgoing:
        item = await build_item(c, c.receiver_id, "pending_sent")
        if item:
            out_list.append(item)

    return {"incoming": inc_list, "outgoing": out_list}
