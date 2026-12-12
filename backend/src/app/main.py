from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.rag import router as rag_router
from app.api.agent import router as agent_router
from app.api.approvals import router as approvals_router
from app.api.conversations import router as conversations_router

from app.core.config import settings


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered Knowledge Assistant",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


# Register chat API
app.include_router(
    chat_router,
    prefix="/api/v1"
)


# Register document API
app.include_router(
    documents_router,
    prefix="/api/v1"
)


# Register RAG API
app.include_router(
    rag_router,
    prefix="/api/v1"
)

# Register AI Agent API
app.include_router(
    agent_router,
    prefix="/api/v1"
)

# Register Approval API
app.include_router(
    approvals_router,
    prefix="/api/v1"
)


# Register Conversation API
app.include_router(
    conversations_router,
    prefix="/api/v1"
)


@app.get("/")
async def root():

    return {
        "message": "Welcome to Knowly AI",
        "status": "running"
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }
