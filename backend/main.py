from dotenv import load_dotenv

# Load environment variables FIRST, before any other imports
# This ensures GROQ_API_KEY is available when core.policy initializes the RAG system
load_dotenv()

from fastapi import FastAPI
from api.chat import router as chat_router
from api.reset import router as reset_router
from api.health import router as health_router
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="HR Policy Conversational Chatbot")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(chat_router, prefix="/chat")
app.include_router(reset_router, prefix="/chat/reset")
app.include_router(health_router, prefix="/health")

@app.get("/health")
def health():
    return {"status": "Backend is running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
