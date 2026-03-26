import time
from fastapi import Request
from datetime import datetime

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
        "response_time_ms" : execution_time,
        "Timestamp" : datetime.now()
    })

    return response

