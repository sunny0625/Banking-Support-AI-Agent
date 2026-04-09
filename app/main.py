from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
import logging

logging.basicConfig(level="INFO")

app = FastAPI(title="Banking Support Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(chat_router, prefix="/api/v1", tags=["banking-chat"])

@app.get("/health")
async def health():
    return {"status": "ok", "service": "banking-support-agent"}

# Run: uvicorn app.main:app --reload --port 8000