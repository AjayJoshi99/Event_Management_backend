from fastapi import FastAPI
from contextlib import asynccontextmanager
import pymongo 
from .api.auth_api import auth_router
from .api.admin_api import admin_route
from .api.user_api import user_router
from .api.super_admin_api import admin_register
from app.dependencies.connection import client
from app.middleware.route_log_middleware import log_requests_middleware
from app.middleware.rate_limiting_redis import rate_limiter_using_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = client['development-db']
    collection = db['bookings']

    await collection.create_index(
        [("user_id", pymongo.ASCENDING), ("event_id", pymongo.ASCENDING)],
        unique=True,
    )
    yield
    client.close()


def create_app(testing: bool = False):
    app = FastAPI(lifespan=lifespan)

    if not testing:
        app.middleware("http")(rate_limiter_using_redis)
        app.middleware("http")(log_requests_middleware)
    
    @app.get("/")
    def home():
        return {"message" : "Welcome to Event Booking & Notification System"}

    app.include_router(router=auth_router, tags=["Auth routes"], prefix="/app/api/v1/auth")
    app.include_router(router=admin_register, tags=["Super admin routes"], prefix="/app/api/v1")
    app.include_router(router=admin_route, tags=["Admin routes"], prefix="/app/api/v1/events")
    app.include_router(router=user_router, tags=["User routes"], prefix="/app/api/v1/bookings")

    return app

app = create_app()



