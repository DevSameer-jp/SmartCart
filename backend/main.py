"""
SmartCart API — FastAPI entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from database import engine
from models import Base
from routers import recommend, cards, stores, offers

# Auto-create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartCart API",
    description="AI-Powered Discount Shopping Assistant for Saudi Arabia",
    version="1.0.0",
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(recommend.router, prefix="/api", tags=["Recommend"])
app.include_router(cards.router,     prefix="/api", tags=["Cards"])
app.include_router(stores.router,    prefix="/api", tags=["Stores"])
app.include_router(offers.router,    prefix="/api", tags=["Offers"])


@app.get("/")
def root():
    return {"message": "SmartCart API is running 🛒", "docs": "/docs"}
