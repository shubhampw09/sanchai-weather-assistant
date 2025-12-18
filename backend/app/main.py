from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import ChatRequest, ChatResponse
from app.agent import run_agent
from app.core.config import ALLOWED_ORIGINS
from app.tools.weather import fetch_weather

app = FastAPI(title="SanchAI Weather Assistant API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/weather")
def weather(city: str):
    """Debug endpoint: fetch weather without LLM."""
    try:
        return {"weather": fetch_weather(city)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"weather_error: {e}")


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        answer = run_agent(req.message)
        if not answer:
            answer = "Sorry, I couldn't generate an answer."
        return ChatResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
