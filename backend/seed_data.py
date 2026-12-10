import asyncio
import random
import uuid
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from app.db.database import AsyncSessionLocal
from app.db.models import User, Profile, Connection

fake = Faker('en_IN')
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEPARTMENTS = ["Computer Science", "Electronics", "Mechanical", "Civil", "BioTech", "Information Technology", "AI & Data Science"]
SUBJECTS = ["Data Structures", "Machine Learning", "Cloud Computing", "Database Management", "Computer Networks", "VLSI", "Thermodynamics", "Robotics", "Web Development"]
SKILLS = ["Python", "Java", "C++", "React", "Node.js", "Docker", "AWS", "SQL", "Figma", "Machine Learning", "Android", "Kotlin"]
CAREER_INTERESTS = ["Software Engineer", "Data Scientist", "Product Manager", "UI/UX Designer", "DevOps Engineer", "Researcher"]

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

async def seed_data():
    print("Starting database seeding with 50 users...")
    
    async with AsyncSessionLocal() as session:
        session: AsyncSession
        
        # 1. Create 50 fake users and their profiles
        new_users = []
        for _ in range(50):
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = f"{first_name.lower()}.{last_name.lower()}@saveetha.com"
            
            # Avoid duplicate emails in the tiny chance faker repeats
            if email in [u.email for u in new_users]:
                continue
                
            user = User(
                id=str(uuid.uuid4()),
                email=email,
                name=f"{first_name} {last_name}",
                hashed_password=get_password_hash("Saveetha123"),
                role="student",
                is_verified=True,
                is_active=True
            )
            
            # Seed UI Faces avatars using dicebear bottts or lorelei
            seed_str = f"{first_name}{last_name}"
            avatar_url = f"https://api.dicebear.com/7.x/notionists/svg?seed={seed_str}"
            
            num_skills = random.randint(2, 5)
            num_subjects = random.randint(2, 4)
            
            profile = Profile(
                id=str(uuid.uuid4()),
                user_id=user.id,
                department=random.choice(DEPARTMENTS),
                year_of_study=random.randint(1, 4),
                bio=fake.paragraph(nb_sentences=2),
                profile_picture_url=avatar_url,
                subjects=random.sample(SUBJECTS, num_subjects),
                skills=random.sample(SKILLS, num_skills),
                academic_interests=random.sample(SUBJECTS, 2),
                career_interests=random.sample(CAREER_INTERESTS, 2),
                availability={"Mon": "Evening", "Wed": "Morning"}
            )
            
            session.add(user)
            session.add(profile)
            new_users.append(user)
            
        print(f"Created {len(new_users)} realistic users.")
        
        # 2. Random Connections
        print("Creating random connections...")
        for i, u1 in enumerate(new_users):
            # Each user connects to 2-4 random people
            targets = random.sample([u for u in new_users if u.id != u1.id], random.randint(2, 4))
            for target in targets:
                # Avoid duplicates
                conn = Connection(
                    id=str(uuid.uuid4()),
                    sender_id=u1.id,
                    receiver_id=target.id,
                    status=random.choice(["accepted", "pending"])
                )
                session.add(conn)
        
        print("Injecting targeted CSE students with specific web/app skills...")
        targeted_skills = ["Python", "React", "SQL", "Java", "HTML", "CSS"]
        cse_dept = "Computer Science & Engineering"
        for i in range(5):
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = f"target.cse.{i}.{random.randint(1000, 9999)}@saveetha.com"
            user = User(
                id=str(uuid.uuid4()),
                email=email,
                name=f"{first_name} {last_name}",
                hashed_password=get_password_hash("Saveetha123"),
                role="student",
                is_verified=True,
                is_active=True
            )
            profile = Profile(
                id=str(uuid.uuid4()),
                user_id=user.id,
                department=cse_dept,
                year_of_study=3,
                bio="Passionate about full-stack development and databases. Looking for study partners!",
                profile_picture_url=f"https://api.dicebear.com/7.x/notionists/svg?seed=cse{i}",
                subjects=["Web Development", "Database Management"],
                skills=targeted_skills,
                academic_interests=["Software Engineering", "Cloud Computing"],
                career_interests=["Full Stack Developer"],
                availability={"Mon": "Evening", "Wed": "Evening"}
            )
            session.add(user)
            session.add(profile)
            new_users.append(user)

        # 3. Seed Realistic Events
        print("Seeding realistic campus events...")
        from datetime import datetime, timedelta, timezone
        from app.db.models import Event, MarketplaceListing
        
        now = datetime.now(timezone.utc)
        events_data = [
            {
                "title": "Saveetha Hackathon 2026",
                "description": "Join the biggest 24-hour hackathon on campus! Build solutions for real-world problems. Cash prizes worth ₹50,000 for the winning team.",
                "type": "hackathon",
                "venue": "Main Auditorium, Block A",
                "organizer": "CSE Department Student Council",
                "date": now + timedelta(days=5),
                "banner_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?q=80&w=600&auto=format&fit=crop"
            },
            {
                "title": "AI & Machine Learning Workshop",
                "description": "A hands-on workshop covering Neural Networks, TensorFlow, and PyTorch. Bring your laptops! Certificate provided upon completion.",
                "type": "workshop",
                "venue": "Lab 3, Tech Park",
                "organizer": "AI & DS Association",
                "date": now + timedelta(days=2),
                "banner_url": "https://images.unsplash.com/photo-1555949963-aa79dcee981c?q=80&w=600&auto=format&fit=crop"
            },
            {
                "title": "Cultural Fest - Sympulse",
                "description": "The annual cultural fest is back! Music, Dance, Drama, and endless food stalls. Register now for the battle of the bands.",
                "type": "cultural",
                "venue": "Open Air Theatre",
                "organizer": "Cultural Committee",
                "date": now + timedelta(days=14),
                "banner_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?q=80&w=600&auto=format&fit=crop"
            },
            {
                "title": "Inter-Department Football Tournament",
                "description": "Cheer for your department in the grand finale of the football tournament.",
                "type": "sports",
                "venue": "Main Sports Ground",
                "organizer": "Sports Board",
                "date": now + timedelta(days=3),
                "banner_url": "https://images.unsplash.com/photo-1574629810360-1ef236402804?q=80&w=600&auto=format&fit=crop"
            }
        ]
        
        for ev in events_data:
            event = Event(
                id=str(uuid.uuid4()),
                title=ev["title"],
                description=ev["description"],
                event_type=ev["type"],
                event_date=ev["date"],
                venue=ev["venue"],
                organizer=ev["organizer"],
                organizer_id=random.choice(new_users).id,
                banner_url=ev["banner_url"],
                max_participants=200
            )
            session.add(event)

        # 4. Seed Realistic Marketplace Listings
        print("Seeding realistic marketplace items...")
        marketplace_data = [
            {
                "title": "Engineering Mathematics II Textbook",
                "description": "Barely used textbook by Dr. G. Balaji. Perfect condition, no markings.",
                "category": "Textbooks",
                "price": 350.0,
                "condition": "Like New",
                "images": ["https://images.unsplash.com/photo-1544947950-fa07a98d237f?q=80&w=400&auto=format&fit=crop"]
            },
            {
                "title": "Casio fx-991EX Scientific Calculator",
                "description": "Used for two semesters. Fully functional, battery replaced recently.",
                "category": "Stationery",
                "price": 750.0,
                "condition": "Good",
                "images": ["https://images.unsplash.com/photo-1611078713061-0004f2f45cc8?q=80&w=400&auto=format&fit=crop"]
            },
            {
                "title": "Mini Drafter + Drawing Board",
                "description": "Essential for Engineering Graphics. Comes with clips and a carry bag.",
                "category": "Lab Equipment",
                "price": 500.0,
                "condition": "Good",
                "images": ["https://images.unsplash.com/photo-1621360841013-c76831f1255c?q=80&w=400&auto=format&fit=crop"]
            },
            {
                "title": "Hostel Mattress - Memory Foam",
                "description": "Single bed size, extremely comfortable. Selling because I am moving out.",
                "category": "Hostel Essentials",
                "price": 1200.0,
                "condition": "Fair",
                "images": ["https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=400&auto=format&fit=crop"]
            },
            {
                "title": "Arduino Uno R3 Starter Kit",
                "description": "Complete kit with breadboard, jumper wires, LEDs, and sensors. Great for mini projects.",
                "category": "Electronics",
                "price": 900.0,
                "condition": "Brand New",
                "images": ["https://images.unsplash.com/photo-1555664424-778a1e5e1b48?q=80&w=400&auto=format&fit=crop"]
            }
        ]
        
        for item in marketplace_data:
            listing = MarketplaceListing(
                id=str(uuid.uuid4()),
                title=item["title"],
                description=item["description"],
                category=item["category"],
                price=item["price"],
                condition=item["condition"],
                images=item["images"],
                seller_id=random.choice(new_users).id,
                status="available"
            )
            session.add(listing)

        await session.commit()
        print("Database seeding completed successfully!")

if __name__ == "__main__":
    asyncio.run(seed_data())
