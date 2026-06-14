from celery import shared_task
import asyncio
import boto3

from app.core.config import settings
from app.utils.redis_helper import store_email_token
from app.core.security import create_verification_token



ses_client = boto3.client(
    "ses",
    region_name=settings.AWS_REGION,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
)


@shared_task
def send_mail(email_to: str):
    asyncio.run(_send_email(email_to))


@shared_task
def send_notification_mail(email_to: str, event_data: dict):
    asyncio.run(_send_notification_email(email_to, event_data))


async def _send_email(email_to: str):

    token = create_verification_token(email_to)

    base_url = "http://127.0.0.1:8000"

    link = f"{base_url}/app/api/v1/auth/verify-email/{token}"

    html_body = f"""
    <h3>Email Verification</h3>
    <p>Your email verification link is:</p>
    <a href="{link}">Click here</a>
    """

    ses_client.send_email(
        Source=settings.SES_FROM_EMAIL,
        Destination={
            "ToAddresses": [email_to]
        },
        Message={
            "Subject": {
                "Data": "Event booking : Email verification"
            },
            "Body": {
                "Html": {
                    "Data": html_body
                }
            }
        }
    )

    store_email_token(token, email_to)

    return {"message": "Email has been sent"}


async def _send_notification_email(email_to: str, event_data: dict):

    html_body = f"""
    <h4>Event id : {event_data['event_id']}</h4>
    <h4>Booking id : {event_data['_id']}</h4>
    <h4>message: Confirmed</h4>
    """

    ses_client.send_email(
        Source=settings.SES_FROM_EMAIL,
        Destination={
            "ToAddresses": [email_to]
        },
        Message={
            "Subject": {
                "Data": "Event booking is confirmed"
            },
            "Body": {
                "Html": {
                    "Data": html_body
                }
            }
        }
    )

    return {"message": "Email has been sent"}