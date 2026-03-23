from fastapi import FastAPI
from contextlib import asynccontextmanager

from .api.auth_api import auth_router
from app.db.connection import client


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    client.close()


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    return {"message" : "Welcome to Event Booking & Notification System"}

app.include_router(router=auth_router, tags=["Auth routes"], prefix="/app/api/v1/auth")