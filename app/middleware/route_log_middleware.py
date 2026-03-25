import time
from fastapi import Request, Depends
from typing import Annotated
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.dependencies.dependencies import get_current_user
from app.dependencies.connection import get_db


async def log_requests_middleware(request: Request, call_next):
    
    endpoint = request.url.path
    method = request.method
    start_time = time.perf_counter()

    response = await call_next(request)
    
    execution_time = time.perf_counter() - start_time
    
    db = get_db()
    collection = db['request_logs']

    await collection.insert_one({
        "Endpoint" : endpoint,
        "Method" : method,
        "Status_code" : response.status_code,
        "Response_time" : execution_time
    })

    return response

