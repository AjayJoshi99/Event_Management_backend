from app.core.redis_setup import redis_server


def check_email_token(token):
    return redis_server.get(token)

def store_email_token(token, user_email):
    redis_server.set(token, user_email)
    redis_server.expire(token, 60)