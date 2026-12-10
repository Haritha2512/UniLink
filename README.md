# 🔗 UniLink — Saveetha University Student Platform

> **Exclusive to @saveetha.com email addresses** — A secure, campus-only platform for academic collaboration, study partner matching, events, and peer-to-peer marketplace.

---

## 🏗️ Project Structure

```
unilink/
├── backend/        # FastAPI (Python 3.11) — REST API
├── frontend/       # React 18 + Vite + TypeScript — Web App
├── android/        # Kotlin + Jetpack Compose — Android App
└── docker-compose.yml
```

---

## 🚀 Phase 1 — What's Built

### ✅ Backend (FastAPI)
| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/auth/register` | POST | Register with @saveetha.com email, sends OTP |
| `/api/v1/auth/verify-otp` | POST | Verify OTP, returns JWT tokens |
| `/api/v1/auth/login` | POST | Login, returns JWT tokens |
| `/api/v1/auth/refresh` | POST | Refresh token rotation |
| `/api/v1/auth/logout` | POST | Blacklist tokens via Redis |
| `/api/v1/auth/me` | GET | Get current user |
| `/api/v1/auth/fcm-token` | PUT | Update FCM push token |
| `/health` | GET | Health check |

### ✅ Web Frontend (React)
- Landing page with animated hero, stats, features grid
- Register page with @saveetha.com domain enforcement
- Login page with protected route redirect
- OTP verify page with 6-digit input, paste support, 60s resend
- Dashboard with quick-access cards for all platform sections
- Zustand auth store with token persistence
- Axios client with auto refresh-token retry

### ✅ Android App (Kotlin)
- Animated splash screen
- Login, Register, OTP Verify screens (Jetpack Compose)
- AuthViewModel + AuthRepository (MVVM + Clean Architecture)
- Hilt dependency injection
- EncryptedSharedPreferences token storage
- Retrofit + OkHttp API client with JWT interceptor
- FCM push notification service
- Material3 dark theme matching web design

---

## 🛠️ Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+
- Android Studio Hedgehog+

### 1. Clone & Configure
```bash
git clone https://github.com/your-org/unilink.git
cd unilink
cp backend/.env.example backend/.env
# Edit backend/.env with your RESEND_API_KEY and SECRET_KEY
```

### 2. Start with Docker (Recommended)
```bash
docker-compose up --build
```
- **API**: http://localhost:8000/docs
- **Web**: http://localhost:5173
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### 3. Start Backend Manually
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 4. Start Frontend Manually
```bash
cd frontend
npm install
npm run dev
```

### 5. Database Migrations
```bash
cd backend
alembic upgrade head
```

### 6. Run Tests
```bash
cd backend
pip install aiosqlite
pytest -v
```

### 7. Android Setup
1. Open `android/` folder in Android Studio
2. Add your `google-services.json` to `android/app/`
3. Update `BASE_URL` in `app/build.gradle.kts` if needed
4. Run on emulator or device

---

## 🔐 Environment Variables

| Variable | Description | Example |
|---|---|---|
| `DATABASE_URL` | PostgreSQL async connection string | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SECRET_KEY` | JWT signing key (32+ chars) | `your-secret-key-here` |
| `RESEND_API_KEY` | Resend email API key | `re_xxxxxxxxxxxx` |
| `FROM_EMAIL` | Sender email address | `noreply@saveetha.com` |
| `ALLOWED_EMAIL_DOMAIN` | Enforced email domain | `saveetha.com` |
| `FRONTEND_URL` | Web app URL (for CORS + emails) | `http://localhost:5173` |

---

## 📦 Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI 0.111 + Python 3.11 |
| Database | PostgreSQL 15 (async via SQLAlchemy 2) |
| Cache | Redis 7 (OTP store, token blocklist) |
| Auth | JWT (jose) + bcrypt + EncryptedSharedPreferences |
| Email | Resend API |
| Web Frontend | React 18 + Vite + TypeScript + Zustand |
| Android | Kotlin + Jetpack Compose + Hilt + Retrofit + Room |
| Push | Firebase Cloud Messaging (FCM) |
| Container | Docker + Docker Compose |

---

## 📋 Upcoming Phases

| Phase | Feature |
|---|---|
| **Phase 2** | Student Profile System |
| **Phase 3** | Study Partner Matching |
| **Phase 4** | Academic Collaboration Hub |
| **Phase 5** | Events & Opportunities |
| **Phase 6** | Campus Marketplace |
| **Phase 7** | Realtime Messaging (WebSocket) |
| **Phase 8** | Push Notifications |
| **Phase 9** | Admin Dashboard |
| **Phase 10** | Production Deployment |

---

## 📁 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

*Built for Saveetha University students 🎓*
