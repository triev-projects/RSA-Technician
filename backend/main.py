from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from routers import riders, tickets, technicians, dashboard, users
import scheduler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("triev_rsa")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("TriEV RSA ERP starting up...")
    scheduler.start()
    yield
    logger.info("TriEV RSA ERP shutting down...")
    scheduler.stop()


app = FastAPI(
    title="TriEV RSA ERP",
    description="Roadside Assistance Management System",
    version="2.0.0",
    lifespan=lifespan
)

# -----------------------------------------------
# CORS — allow frontend origins
# -----------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten to your domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------
# Routers
# -----------------------------------------------
app.include_router(riders.router,       tags=["Riders"])
app.include_router(tickets.router,      tags=["Tickets"])
app.include_router(technicians.router,  tags=["Technicians"])
app.include_router(dashboard.router,    tags=["Dashboard"])
app.include_router(users.router,        tags=["Users"])

# -----------------------------------------------
# Static frontend
# -----------------------------------------------
app.mount("/app", StaticFiles(directory="../frontend"), name="frontend")


@app.get("/", tags=["Health"])
def root():
    return {
        "system": "TriEV RSA ERP",
        "version": "2.0.0",
        "status": "running"
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
