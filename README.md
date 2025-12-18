# SanchAI Weather Assistant (React + FastAPI + LangChain + OpenRouter)

Minimal tech-assessment project:

- **Frontend:** React (Vite) chat UI
- **Backend:** FastAPI
- **LLM:** OpenRouter via **LangChain ChatOpenAI** (OpenAI-compatible endpoint)
- **Tool:** `get_weather(city)` uses **Open‑Meteo** (geocoding + forecast) to fetch current weather

## 1) Prerequisites

- Node.js 18+ (or 20+ recommended)
- Python 3.10+ (3.11 recommended)
- OpenRouter API key

## 2) Run locally (recommended)

### Backend
```bash
cd backend
cp .env.example .env
# edit .env and set OPENROUTER_API_KEY
python -m venv .venv
source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

> By default the frontend calls `/api/...` (dev proxy). If you want, you can set `VITE_API_BASE=http://localhost:8000` to call the backend directly.
```bash
cd ../frontend
npm install
npm run dev
```

Open: http://localhost:5173

## 3) Run with Docker Compose (optional)

Docker compose sets `VITE_API_BASE=http://localhost:8000` automatically.

```bash
# Create backend/.env first (docker-compose expects it)
cp backend/.env.example backend/.env
# edit backend/.env and set OPENROUTER_API_KEY
docker compose up --build
```

Frontend: http://localhost:5173  
Backend health: http://localhost:8000/api/health

## 4) API

- `GET /api/health`
- `POST /api/chat`  
  Body: `{ "message": "What's the weather in Pune today?" }`  
  Response: `{ "answer": "..." }`

## Notes

- Choose an OpenRouter model that supports **tool/function calling**.
- Weather data: Open‑Meteo (no API key needed). The backend resolves city → lat/lon using the geocoding API, then calls the forecast endpoint for current conditions.
