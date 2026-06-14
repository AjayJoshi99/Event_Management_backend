import time
from fastapi import Request
from datetime import datetime
import json

from app.core.config import settings
from app.repositories.request_logging_repo import RequestLogging

import boto3

sqs = boto3.client(
    "sqs",
    region_name=settings.AWS_REGION
)

QUEUE_URL = settings.SQS_QUEUE

async def log_requests_middleware(request: Request, call_next):

    if request.url.path == "/":
        return await call_next(request)

    endpoint = request.url.path
    method = request.method

    start_time = time.perf_counter()

    response = await call_next(request)

    execution_time = time.perf_counter() - start_time

    data = {
        "Endpoint": endpoint,
        "Method": method,
        "Status_code": response.status_code,
        "response_time_ms": execution_time,
        "Timestamp": str(datetime.now())  # IMPORTANT
    }

    try:
        obj = RequestLogging()
        await obj.inser_log_to_db(data)

    except Exception as e:
        print(f"Mongo logging failed: {e}")

    try:
        sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps(data)
        )

    except Exception as e:
        print(f"SQS logging failed: {e}")

    return response