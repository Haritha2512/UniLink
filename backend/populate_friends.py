import asyncio
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import select
from app.db.database import AsyncSessionLocal
from app.db.models import (
    User, Profile, Connection,
    Conversation, ConversationParticipant, Message,
    StudyGroup, GroupMember, Post,
    Event, EventRegistration,
    MarketplaceListing
)
from app.core.security import get_password_hash

async def seed_friends_for_gaurang():
    async with AsyncSessionLocal() as db:
        print("[1] Finding or creating Gaurang...")
        stmt = select(User).where(User.email == "gaurang.divan@saveetha.com")
        res = await db.execute(stmt)
        gaurang = res.scalar_one_or_none()

        if not gaurang:
            gaurang = User(
                id=str(uuid.uuid4()),
                email="gaurang.divan@saveetha.com",
                name="Gaurang Divan",
                hashed_password=get_password_hash("Saveetha123"),
                is_verified=True,
                is_active=True,
                role="student",
            )
            db.add(gaurang)
            await db.flush()
            print(f"Created Gaurang user: {gaurang.id}")
        else:
            print(f"Found Gaurang user: {gaurang.id}")

        # Ensure Gaurang has a profile
        stmt = select(Profile).where(Profile.user_id == gaurang.id)
        res = await db.execute(stmt)
        g_profile = res.scalar_one_or_none()

        if not g_profile:
            g_profile = Profile(
                id=str(uuid.uuid4()),
                user_id=gaurang.id,
                department="Computer Science & Engineering (CSE)",
                year_of_study=3,
                bio="Passionate CSE student exploring Machine Learning, Distributed Systems, and Mobile App Development. Looking for study partners for hackathons!",
                subjects=["Machine Learning", "Data Structures & Algorithms", "Operating Systems", "Database Management Systems"],
                skills=["Python", "Kotlin", "React", "PyTorch", "FastAPI", "SQL"],
                academic_interests=["Artificial Intelligence", "Cloud Computing", "App Development"],
                career_interests=["Software Engineer", "AI Researcher"],
                availability={"weekdays": "Evening 6-9 PM", "weekends": "Afternoon 2-6 PM"}
            )
            db.add(g_profile)
            await db.flush()
            print("Created Gaurang's profile.")

        # Get other verified users with profiles
        stmt = select(User).where(User.id != gaurang.id, User.is_verified == True).limit(20)
        res = await db.execute(stmt)
        other_users = res.scalars().all()
        print(f"[2] Found {len(other_users)} other students to connect with.")

        if len(other_users) < 5:
            print("Not enough other users. Seeding some peer students...")
            demo_peers = [
                ("Aarav Sharma", "aarav.sharma@saveetha.com", "Artificial Intelligence & Data Science (AI&DS)", 3, ["Machine Learning", "Python", "Computer Vision"]),
                ("Diya Patel", "diya.patel@saveetha.com", "Computer Science & Engineering (CSE)", 3, ["Data Structures", "Algorithms", "Java", "C++"]),
                ("Rohan Verma", "rohan.verma@saveetha.com", "Information Technology (IT)", 4, ["Web Development", "React", "Node.js", "Docker"]),
                ("Ananya Reddy", "ananya.reddy@saveetha.com", "Electronics & Communication Engineering (ECE)", 2, ["Digital Signal Processing", "IoT", "Embedded Systems"]),
                ("Karthik Sundar", "karthik.sundar@saveetha.com", "Computer Science & Engineering (CSE)", 3, ["Cybersecurity", "Networking", "Linux", "Python"]),
            ]
            for name, email, dept, yr, skills in demo_peers:
                u_check = await db.execute(select(User).where(User.email == email))
                if not u_check.scalar_one_or_none():
                    u = User(
                        id=str(uuid.uuid4()),
                        email=email,
                        name=name,
                        hashed_password=get_password_hash("Saveetha123"),
                        is_verified=True,
                        is_active=True,
                        role="student",
                    )
                    db.add(u)
                    await db.flush()
                    p = Profile(
                        id=str(uuid.uuid4()),
                        user_id=u.id,
                        department=dept,
                        year_of_study=yr,
                        bio=f"Hi, I'm {name}! Studying at Saveetha University. Happy to connect for study sessions and projects.",
                        subjects=skills[:2],
                        skills=skills,
                        academic_interests=["Research", "Hackathons"],
                        career_interests=["Tech Industry"],
                        availability={"weekdays": "Evening", "weekends": "All Day"}
                    )
                    db.add(p)
                    await db.flush()
                    other_users.append(u)

        # 3. Create Connections (Friends)
        print("[3] Setting up connections...")
        # 4 Accepted Friends
        friends = other_users[:4]
        for f in friends:
            # Check existing connection
            stmt = select(Connection).where(
                ((Connection.sender_id == gaurang.id) & (Connection.receiver_id == f.id)) |
                ((Connection.sender_id == f.id) & (Connection.receiver_id == gaurang.id))
            )
            c_res = await db.execute(stmt)
            existing_conn = c_res.scalar_one_or_none()

            if not existing_conn:
                conn = Connection(
                    id=str(uuid.uuid4()),
                    sender_id=f.id,
                    receiver_id=gaurang.id,
                    status="accepted",
                )
                db.add(conn)
                print(f" -> Added friend connection with {f.name} (Accepted)")
            else:
                existing_conn.status = "accepted"

        # 2 Incoming Pending Requests (Other students sent to Gaurang)
        pending_incoming = other_users[4:6]
        for p in pending_incoming:
            stmt = select(Connection).where(
                ((Connection.sender_id == p.id) & (Connection.receiver_id == gaurang.id)) |
                ((Connection.sender_id == gaurang.id) & (Connection.receiver_id == p.id))
            )
            c_res = await db.execute(stmt)
            if not c_res.scalar_one_or_none():
                conn = Connection(
                    id=str(uuid.uuid4()),
                    sender_id=p.id,
                    receiver_id=gaurang.id,
                    status="pending",
                )
                db.add(conn)
                print(f" -> Added incoming pending request from {p.name}")

        # 1 Outgoing Pending Request (Gaurang sent to another student)
        if len(other_users) > 6:
            out_p = other_users[6]
            stmt = select(Connection).where(
                ((Connection.sender_id == gaurang.id) & (Connection.receiver_id == out_p.id)) |
                ((Connection.sender_id == out_p.id) & (Connection.receiver_id == gaurang.id))
            )
            c_res = await db.execute(stmt)
            if not c_res.scalar_one_or_none():
                conn = Connection(
                    id=str(uuid.uuid4()),
                    sender_id=gaurang.id,
                    receiver_id=out_p.id,
                    status="pending",
                )
                db.add(conn)
                print(f" -> Added outgoing pending request to {out_p.name}")

        await db.flush()

        # 4. Create Active Chat Conversations with Friends
        print("[4] Creating chat conversations & messages...")
        chat_templates = [
            ("Hey Gaurang! Did you finish the Machine Learning lab assignment for this week?", "Hey! Almost done, just tuning the neural network hyperparameters.", "Awesome! Let's compare results in the library around 4 PM?"),
            ("Hi Gaurang, are you participating in the upcoming Saveetha AI Hackathon?", "Yes, definitely! Are you looking for teammates?", "Yes! Let's team up, our skills complement each other perfectly."),
            ("Hello Gaurang, do you have the lecture notes for Operating Systems Chapter 4?", "Yes, I uploaded them to our CSE study squad group!", "Thanks a lot, that saves me so much time! 🙌"),
            ("Hey! Great connecting with you on UniLink.", "Likewise! Let me know if you ever want to study for algorithms together.", "Will do! See you in class tomorrow.")
        ]

        for i, friend in enumerate(friends):
            # Check existing direct conversation
            # For simplicity, create conversation if not exists
            conv_id = str(uuid.uuid4())
            conv = Conversation(
                id=conv_id,
                type="direct",
            )
            db.add(conv)
            await db.flush()

            # Add participants
            p1 = ConversationParticipant(id=str(uuid.uuid4()), conversation_id=conv_id, user_id=gaurang.id)
            p2 = ConversationParticipant(id=str(uuid.uuid4()), conversation_id=conv_id, user_id=friend.id)
            db.add_all([p1, p2])

            # Add sample messages
            tpl = chat_templates[i % len(chat_templates)]
            now = datetime.now(timezone.utc) - timedelta(hours=3 - i)

            m1 = Message(
                id=str(uuid.uuid4()),
                conversation_id=conv_id,
                sender_id=friend.id,
                content=tpl[0],
                created_at=now,
            )
            m2 = Message(
                id=str(uuid.uuid4()),
                conversation_id=conv_id,
                sender_id=gaurang.id,
                content=tpl[1],
                created_at=now + timedelta(minutes=5),
            )
            m3 = Message(
                id=str(uuid.uuid4()),
                conversation_id=conv_id,
                sender_id=friend.id,
                content=tpl[2],
                created_at=now + timedelta(minutes=12),
            )
            db.add_all([m1, m2, m3])
            print(f" -> Created chat room with {friend.name} (3 messages)")

        await db.flush()

        # 5. Join Study Groups
        print("[5] Adding Gaurang to Study Groups...")
        stmt = select(StudyGroup).limit(3)
        res = await db.execute(stmt)
        groups = res.scalars().all()

        if not groups:
            # Create a sample study group
            g1 = StudyGroup(
                id=str(uuid.uuid4()),
                name="AI & Deep Learning Study Squad",
                description="Saveetha CSE & AI&DS students collaborating on machine learning algorithms, coursework, and Kaggle competitions.",
                department="Computer Science & Engineering (CSE)",
                subject="Machine Learning",
                admin_id=friends[0].id if friends else gaurang.id,
            )
            g2 = StudyGroup(
                id=str(uuid.uuid4()),
                name="Competitive Programming & DSA Club",
                description="Daily LeetCode discussions, graph algorithms, dynamic programming, and interview preparation for top tech roles.",
                department="Information Technology (IT)",
                subject="Data Structures & Algorithms",
                admin_id=friends[1].id if len(friends) > 1 else gaurang.id,
            )
            db.add_all([g1, g2])
            await db.flush()
            groups = [g1, g2]

        for g in groups:
            m_check = await db.execute(select(GroupMember).where(GroupMember.group_id == g.id, GroupMember.user_id == gaurang.id))
            if not m_check.scalar_one_or_none():
                gm = GroupMember(
                    id=str(uuid.uuid4()),
                    group_id=g.id,
                    user_id=gaurang.id,
                    role="member"
                )
                db.add(gm)
                print(f" -> Joined group: {g.name}")

        # 6. Event Registration
        print("[6] Registering for campus events...")
        stmt = select(Event).limit(2)
        res = await db.execute(stmt)
        events = res.scalars().all()

        if not events:
            ev = Event(
                id=str(uuid.uuid4()),
                title="Saveetha AI & Robotics Hackathon 2026",
                description="A 24-hour university-wide hackathon focusing on Generative AI, Robotics, and IoT solutions for smart campus problems. Cash prizes up to ₹1,00,000!",
                event_type="hackathon",
                event_date=datetime.now(timezone.utc) + timedelta(days=5),
                venue="Main Tech Auditorium & Lab 4",
                organizer="Department of CSE & AI Club",
                max_participants=200,
            )
            db.add(ev)
            await db.flush()
            events = [ev]

        for ev in events:
            reg_check = await db.execute(select(EventRegistration).where(EventRegistration.event_id == ev.id, EventRegistration.user_id == gaurang.id))
            if not reg_check.scalar_one_or_none():
                reg = EventRegistration(
                    id=str(uuid.uuid4()),
                    event_id=ev.id,
                    user_id=gaurang.id,
                )
                db.add(reg)
                print(f" -> Registered for event: {ev.title}")

        await db.commit()
        print("\n[SUCCESS] Successfully seeded friends, connections, messages, groups & events for Gaurang!")

if __name__ == "__main__":
    asyncio.run(seed_friends_for_gaurang())
