import time
from fastapi import Request
from datetime import datetime

from app.repositories.request_logging_repo import RequestLogging


async def log_requests_middleware(request: Request, call_next):
    """
    This middleware function logs details of each incoming HTTP request, including the endpoint, method, status code, response time, and timestamp. It captures the start time before processing the request and calculates the execution time after receiving the response. The log data is then stored in a MongoDB collection named 'request_logs' for future analysis and monitoring.
    
    :param request: The incoming HTTP request
    :type request: Request
    :param call_next: The next middleware function in the chain
    """
    
    endpoint = request.url.path
    method = request.method
    start_time = time.perf_counter()

    response = await call_next(request)
    
    execution_time = time.perf_counter() - start_time
    
    data = {
        "Endpoint" : endpoint,
        "Method" : method,
        "Status_code" : response.status_code,
        "response_time_ms" : execution_time,
        "Timestamp" : datetime.now()
    }

    obj = RequestLogging()
    await obj.inser_log_to_db(data)

    return response

