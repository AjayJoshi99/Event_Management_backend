from app.core.redis_setup import redis_server
from datetime import datetime


EVENT_LIST = "event:lists"

def check_email_token(token : str) -> str:
    return redis_server.get(token)


def store_email_token(token : str, user_email : str) -> None :
    redis_server.set(token, user_email)
    redis_server.expire(token, 120)


def get_event_list():
    print("1")
    return redis_server.lrange(EVENT_LIST, 0, -1)


# def add_event(key : str, event_data : dict):
#     redis_server.hset(key, mapping=event_data)
#     redis_server.expire(key, 120)


# def get_event(key : str):
#     return redis_server.hgetall(key)


def add_event_to_list(event_id : str):
    print("2")
    redis_server.rpush(EVENT_LIST, event_id)
    redis_server.expire(EVENT_LIST, 60)


# def update_event(key : str, event_data : dict):
#     redis_server.delete(key)
#     redis_server.hset(key, mapping=event_data)


def delete_event(key : str):
    print("3")
    redis_server.delete(key)


def delete_event_list():
    print("4")
    redis_server.delete(EVENT_LIST)


def create_event_list(values):
    print("5")
    redis_server.rpushx(EVENT_LIST, values)


def prepare_for_redis(data: dict):
    return {
        k: (v.isoformat() if isinstance(v, datetime) else v) # 'v' is still an UpdateResult here!
        for k, v in data.items()
    }

def update_event(key: str, event_data: dict):
    print("6")
    redis_server.hset(key, mapping=prepare_for_redis(event_data))


def get_event(key: str):
    print("7")
    return redis_server.hgetall(key)


def add_event(key: str, event_data: dict):
    print("8")
    redis_server.hset(key, mapping=prepare_for_redis(event_data))
    redis_server.expire(key, 120)
