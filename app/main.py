
from fastapi import FastAPI
from app.api.router import api_router
import app.database.models
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="TrustDesk API",
    description="Backend for the TrustDesk AI Support Operations Agent",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://trustdesk-frontend.vercel.app",
        "https://trustdesk-frontend-hbgqnxn47-sarinicareer.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/")
def home():
    return {"message": "Welcome to TrustDesk API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
