import asyncio
import time
import json
from datetime import datetime
import functools
from fastapi import HTTPException

from app.repositories.notification_repo import store_notification_log_repo


def retry(max_attempts=3, delay=1, backoff=2):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            print("Retry decorator working")
            current_delay = delay
            start = time.perf_counter()
            for attempt in range(1, max_attempts + 1):
                try:
                    result = await func(*args, **kwargs)
                    event_data = args[1] if len(args) > 1 else {}
                    if isinstance(event_data, str):
                        event_data = json.loads(event_data)
                    details = {
                        "booking_id" : event_data['_id'],
                        "user_id" : event_data['user_id'],
                        "message": "Booking confirmed",
                        "status": "sent",
                        "attempts": attempt,
                        "response_time_ms" : start-time.perf_counter(),
                        "sent_at": datetime.now() 
                    }
                    await store_notification_log_repo(details)
                    return result 
                except HTTPException :
                    if attempt == max_attempts:
                        details = {
                            "booking_id" : None,
                            "user_id" : event_data['user_id'],
                            "message": "Booking is not confirmed",
                            "status": "failed",
                            "attempts": attempt,
                            "response_time_ms" : start-time.perf_counter(),
                            "sent_at": datetime.now() 
                        }
                        try:
                            await store_notification_log_repo(details)
                        except Exception as db_err:
                            print(f"Database Log Error: {db_err}")
                        raise HTTPException(status_code=403, detail="Notification failed")
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff  
        return wrapper
    return decorator
