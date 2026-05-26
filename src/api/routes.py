from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from src.api.models import ChatRequest, ChatResponse, HealthResponse
from src.agent.openai_client import create_client, chat
from src.config import get_settings, Settings
from src.api.auth import verify_api_key
import os

router = APIRouter()

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")


@router.get("/", include_in_schema=False)
def root():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse()


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
def chat_endpoint(request: ChatRequest, settings: Settings = Depends(get_settings)):
    client = create_client(settings)
    messages = [m.model_dump() for m in request.messages]
    try:
        reply = chat(client, settings.azure_openai_deployment, messages)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Azure OpenAI error: {e}")
    return ChatResponse(reply=reply)
