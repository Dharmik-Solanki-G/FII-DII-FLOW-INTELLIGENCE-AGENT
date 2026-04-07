# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import sys

# Add backend dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import engine, SessionLocal
from models import Base
from api.routes_flows import router as flows_router
from api.routes_prediction import router as prediction_router
from api.routes_accuracy import router as accuracy_router
from api.routes_sectors import router as sectors_router
from scheduler.jobs import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and start scheduler
    Base.metadata.create_all(bind=engine)
    start_scheduler()
    yield
    # Shutdown cleanup if needed


app = FastAPI(
    title="FLOWSENSE-IN API",
    description="FII/DII Flow Intelligence for Indian Equity Markets",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(flows_router, prefix="/api/v1")
app.include_router(prediction_router, prefix="/api/v1")
app.include_router(accuracy_router, prefix="/api/v1")
app.include_router(sectors_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "operational", "service": "FLOWSENSE-IN"}


@app.get("/")
def root():
    return {
        "product": "FLOWSENSE-IN",
        "version": "1.0.0",
        "endpoints": ["/api/v1/flows", "/api/v1/prediction", "/api/v1/accuracy", "/api/v1/sectors"]
    }
