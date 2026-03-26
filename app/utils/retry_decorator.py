import time
import json
import asyncio
from datetime import datetime
import functools
from fastapi import HTTPException

from app.repositories.notification_repo import store_notification_log_repo


def retry(max_attempts=3, delay=1, backoff=2):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    event_data = args[1] if len(args) > 1 else {}
                    if isinstance(event_data, str):
                        event_data = json.loads(event_data)
                    print(event_data)
                    details = {
                        "booking_id" : event_data['_id'],
                        "user_id" : event_data['user_id'],
                        "message": "Booking confirmed",
                        "status": "sent",
                        "attempts": 3,
                        "sent_at": datetime.now() 
                    }
                    asyncio.run(store_notification_log_repo(details))
                    return result 
                except HTTPException :
                    if attempt == max_attempts:
                        details = {
                            "booking_id" : None,
                            "user_id" : event_data['user_id'],
                            "message": "Booking is not confirmed",
                            "status": "failed",
                            "attempts": 3,
                            "sent_at": datetime.now() 
                        }
                        try:
                            asyncio.run(store_notification_log_repo(details))
                        except Exception as db_err:
                            print(f"Database Log Error: {db_err}")
                        raise HTTPException(status_code=403, detail="Notification failed")
                    time.sleep(current_delay)
                    current_delay *= backoff  
        return wrapper
    return decorator
