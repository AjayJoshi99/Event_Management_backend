from app.core.redis_setup import redis_server
from datetime import datetime


EVENT_LIST = "event:lists"

def check_email_token(token : str) -> str:
    return redis_server.get(token)


def store_email_token(token : str, user_email : str) -> None :
    redis_server.set(token, user_email)
    redis_server.expire(token, 120)


def get_event_list():
    return redis_server.lrange(EVENT_LIST, 0, -1)


def add_event_to_list(event_id : str):
    redis_server.rpush(EVENT_LIST, event_id)
    redis_server.expire(EVENT_LIST, 60)


def delete_event(key : str):
    redis_server.delete(key)


def delete_event_list():
    redis_server.delete(EVENT_LIST)


def create_event_list(values):
    if values:
        return redis_server.rpushx(EVENT_LIST, *values)
    return 0

def store_events_in_cache(events):
    if not events: return
    redis_server.delete(EVENT_LIST)

    event_ids = []

    for event in events:
        event_id = str(event["Event_Id"])  
        event_ids.append(event_id)
        redis_server.delete(f"event:{event_id}")
        redis_server.hset(
            f"event:{event_id}",
            mapping=prepare_for_redis(event)
        )
        redis_server.expire(f"event:{event_id}", 120)

    redis_server.rpush(EVENT_LIST, *event_ids)
    redis_server.expire(EVENT_LIST, 60)
    

def prepare_for_redis(data: dict):
    return {
        k: (v.isoformat() if isinstance(v, datetime) else v) 
        for k, v in data.items()
    }


def update_event(key: str, event_data: dict):
    redis_server.hset(key, mapping=prepare_for_redis(event_data))


def get_event(key: str):
    return redis_server.hgetall(key)


def add_event(key: str, event_data: dict):
    redis_server.hset(key, mapping=prepare_for_redis(event_data))
    redis_server.expire(key, 120)
