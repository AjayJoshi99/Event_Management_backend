from app.core.redis_setup import redis_server
from datetime import datetime


EVENT_LIST = "event:lists"

def check_email_token(token : str) -> str:
    """ This function checks the validity of an email verification token by retrieving the associated email address from the Redis cache. It takes a token as input and returns the email address if the token is valid and exists in the cache. If the token is invalid or has expired, it will return None. This is typically used in the email verification process to confirm that a user has access to the email address they provided during registration."""
    return redis_server.get(token)


def store_email_token(token : str, user_email : str) -> None :
    """ This function stores an email verification token in the Redis cache along with the associated email address. It takes a token and a user email as input and saves this information in the cache with an expiration time of 120 seconds (2 minutes). This is used during the email verification process to temporarily store the token and email address, allowing the application to verify the user's email when they click on the verification link containing the token."""
    redis_server.set(token, user_email)
    redis_server.expire(token, 120)


def get_event_list():
    """ This function retrieves the list of event IDs from the Redis cache. It returns a list of event IDs that are currently stored in the cache under the key defined by EVENT_LIST. If there are no event IDs in the cache, it will return an empty list. This is used to quickly access the list of events without having to query the database, improving performance for frequently accessed data."""
    return redis_server.lrange(EVENT_LIST, 0, -1)


def add_event_to_list(event_id : str):
    """ This function adds a new event ID to the list of events stored in the Redis cache. It takes an event ID as input and appends it to the list defined by the key EVENT_LIST. After adding the event ID, it sets an expiration time of 60 seconds for the entire list. This is used to keep the list of events in the cache up-to-date and ensure that it does not become stale, while also allowing for quick access to recently added events."""
    redis_server.rpush(EVENT_LIST, event_id)
    redis_server.expire(EVENT_LIST, 60)


def delete_event(key : str):
    """ This function deletes a specific event from the Redis cache based on the provided key. It takes a key as input, which corresponds to the specific event data stored in the cache (e.g., "event:{event_id}"). The function removes the event data associated with that key from the cache, ensuring that outdated or deleted events are no longer accessible through the cache."""
    redis_server.delete(key)


def delete_event_list():
    """ This function deletes the entire list of event IDs from the Redis cache. It removes the key defined by EVENT_LIST, which contains the list of event IDs. This is typically used when there are significant changes to the events (e.g., multiple events added, updated, or deleted) to ensure that the cache is cleared and can be repopulated with fresh data on the next access."""
    redis_server.delete(EVENT_LIST)


def create_event_list(values):
    """ This function creates a new list of event IDs in the Redis cache. It takes a list of event IDs as input and stores them under the key defined by EVENT_LIST. If the list is empty, it returns 0. This is used to initialize the event list in the cache."""
    if values:
        return redis_server.rpushx(EVENT_LIST, *values)
    return 0

def store_events_in_cache(events):
    """ This function stores a list of event data in the Redis cache. It takes a list of events as input, where each event is expected to be a dictionary containing event details. The function first checks if the list of events is empty; if it is, it returns without doing anything. If there are events to store, it deletes the existing event list from the cache and then iterates through each event, storing its details in the cache under a key formatted as "event:{event_id}". Each event's details are stored as a hash in Redis, and an expiration time of 120 seconds is set for each event. Finally, the function updates the main event list in the cache with the new event IDs and sets an expiration time of 60 seconds for the entire list. This ensures that the cache remains up-to-date with the latest event information while also managing cache expiration effectively."""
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
    """ This function prepares a dictionary of event data for storage in the Redis cache. It takes a dictionary as input and processes its values to ensure that any datetime objects are converted to ISO format strings, which can be easily stored in Redis. The function iterates through each key-value pair in the dictionary, checks if the value is an instance of datetime, and if so, converts it to an ISO format string. If the value is not a datetime object, it remains unchanged. The resulting dictionary is then returned, ready for storage in Redis."""
    return {
        k: (v.isoformat() if isinstance(v, datetime) else v) 
        for k, v in data.items()
    }


def update_event(key: str, event_data: dict):
    """ This function updates the details of a specific event in the Redis cache. It takes a key (formatted as "event:{event_id}") and a dictionary of event data as input. The function uses the hset method to update the hash stored at the specified key with the new event data. Before storing the data, it prepares the event data using the prepare_for_redis function to ensure that any datetime objects are properly formatted for storage in Redis. This allows for efficient updating of event details in the cache without needing to delete and recreate the entire event entry."""
    redis_server.hset(key, mapping=prepare_for_redis(event_data))


def get_event(key: str):
    """ This function retrieves the details of a specific event from the Redis cache. It takes a key (formatted as "event:{event_id}") as input and uses the hgetall method to fetch all the fields and values associated with that key. The function returns a dictionary containing the event details stored in the cache. If the key does not exist in the cache, it will return an empty dictionary. This allows for quick access to event information without needing to query the database, improving performance for frequently accessed events."""
    return redis_server.hgetall(key)


def add_event(key: str, event_data: dict):
    """ This function adds a new event to the Redis cache. It takes a key (formatted as "event:{event_id}") and a dictionary of event data as input. The function uses the hset method to store the event data as a hash in Redis under the specified key. Before storing the data, it prepares the event data using the prepare_for_redis function to ensure that any datetime objects are properly formatted for storage in Redis. After adding the event data to the cache, it sets an expiration time of 120 seconds for that specific event entry, ensuring that the cache remains up-to-date and does not contain stale data."""
    redis_server.hset(key, mapping=prepare_for_redis(event_data))
    redis_server.expire(key, 120)
