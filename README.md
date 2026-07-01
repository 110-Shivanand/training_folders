# FastAPI OAuth2 + Streamlit Demo

A minimal full-stack demo showing:
- **FastAPI** OAuth2 Password Flow with JWT access tokens
- **Streamlit** UI that logs in, stores the token, and calls protected endpoints

## Project structure

```
oauth/
├── backend/
│   ├── main.py              # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── app.py               # Streamlit app
│   └── requirements.txt
└── README.md
```

## Quick start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
# API running at http://localhost:8000
# Swagger UI at http://localhost:8000/docs
```

### 2. Frontend (new terminal)

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
# UI running at http://localhost:8501
```

## Demo credentials

| Username | Password |
|----------|----------|
| alice    | secret   |
| bob      | secret   |

## How it works

```
Streamlit                        FastAPI
   │                                │
   │  POST /token                   │
   │  {username, password} ────────►│
   │                                │  verify password (bcrypt)
   │◄──── {access_token, type} ─────│  sign JWT (HS256)
   │                                │
   │  GET /users/me                 │
   │  Authorization: Bearer <jwt> ─►│
   │                                │  decode & verify JWT
   │◄──── {username, email, …} ─────│  return user data
   │                                │
   │  GET /items                    │
   │  Authorization: Bearer <jwt> ─►│  same auth dependency
   │◄──── [{id, name, owner}, …] ───│
```

## API endpoints

| Method | Path         | Auth required | Description              |
|--------|--------------|---------------|--------------------------|
| POST   | `/token`     | No            | Login → get JWT token    |
| GET    | `/users/me`  | Yes           | Current user profile     |
| GET    | `/items`     | Yes           | List of items            |
| GET    | `/`          | No            | Health check             |
