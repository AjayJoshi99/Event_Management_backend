from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from celery import shared_task
import asyncio

from app.core.config import settings
from app.utils.redis_helper import store_email_token
from app.core.security import create_verification_token
from app.utils.retry_decorator import retry 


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


@shared_task
def send_mail(email_to: str):
    asyncio.run(_send_email(email_to))


@shared_task
def send_notification_mail(email_to: str, event_data : dict):
    asyncio.run(_send_notification_email(email_to, event_data))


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

    store_email_token(token, email_to)

    return {"message": "Email has been sent"}

@retry()
async def _send_notification_email(email_to: str, event_data : dict):

    print("Sending notification mail")
    print(event_data)
    message = MessageSchema(
        subject="Event booking is confirmed",
        recipients=[email_to],
        body=f"<h4>Event id : {event_data['event_id']}</h4>" \
        f"<h4>Booking id : {event_data['_id']}</h4>" \
        f"<h4>message: Confirmed</h4>",
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    await fm.send_message(message)

    return {"message": "Email has been sent"}