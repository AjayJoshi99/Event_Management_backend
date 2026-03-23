from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

from app.core.config import settings
from app.utils.celery_setup import celery_app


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
async def send_email(email_to: str):
    link = ""
    print("Sending mail")
    message = MessageSchema(
        subject="Event booking : Email verification",
        recipients=[email_to],
        body=f"Your email verification link is : {link}",
        subtype=MessageType.plain
    )

    fm = FastMail(conf)
    await fm.send_message(message)
    return {"message": "Email has been sent"}
