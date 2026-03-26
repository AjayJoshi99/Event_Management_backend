from app.core.redis_setup import redis_server


def check_email_token(token : str) -> str:
    return redis_server.get(token)

def store_email_token(token : str, user_email : str) -> None :
    redis_server.set(token, user_email)
    redis_server.expire(token, 120)