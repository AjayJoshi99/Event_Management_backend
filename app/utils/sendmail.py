from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
import asyncio

from app.core.config import settings
from app.core.celery_setup import celery_app
from app.core.redis_setup import redis_server
from app.core.security import create_verification_token


conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_SSL,
    MAIL_SSL_TLS=settings.MAIL_TLS,
    USE_CREDENTIALS=settings.USE_CREDENTIALS
)


@celery_app.task
def send_mail(email_to: str):
    asyncio.run(_send_email(email_to))


async def _send_email(email_to: str):

    token =  create_verification_token(email_to)

    base_url = "http://127.0.0.1:8000" 

    link = f"{base_url}/app/api/v1/auth/verify-email/{token}"

    print("Sending mail")

    message = MessageSchema(
        subject="Event booking : Email verification",
        recipients=[email_to],
        body=f"Your email verification link is : <a href={link}> Click here </a>",
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    await fm.send_message(message)

    redis_server.set(token, email_to)
    redis_server.expire(token, 60)

    return {"message": "Email has been sent"}
