from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, accounts, meetings, opportunities

app = FastAPI(
    title="KAM CRM API",
    description="Key Account Management CRM with AI-powered meeting insights",
    version="1.0.0"
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(meetings.router)
app.include_router(opportunities.router)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/")
async def root():
    return {
        "message": "KAM CRM API",
        "version": "1.0.0",
        "docs": "/docs"
    }
