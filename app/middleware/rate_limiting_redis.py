from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

from app.core.redis_setup import redis_server


async def rate_limiter_using_redis(request: Request, next_call):

    if request.url.path == "/":
        return await next_call(request)

    try:
        client_ip = request.client.host

        key = f"rate_limit:{client_ip}"

        count = redis_server.incr(key)

        if count == 1:
            redis_server.expire(key, 10)

        if count > 10000:
            raise HTTPException(
                status_code=429,
                detail="Too many requests"
            )

        return await next_call(request)

    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.detail}
        )

    except Exception as e:
        print(f"Redis middleware error: {e}")
        return await next_call(request)