from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    MONGODB_URL : str   
    REDIS_HOST : str
    REDIS_PORT : int
    REDIS_URL : str
    CELERY_BROKER : str
    CELERY_BACKEND : str
    USE_CREDENTIALS : bool = True
    SECRET_KEY_ACCESS_TOKEN : str 
    SECRET_KEY_REFRESH_TOKEN : str 
    HASHING_ALGO : str
    TOKEN_ENCODE_ALGORITHM : str
    ACCESS_TOKEN_EXPIRE_MINUTES : int 
    REFRESH_TOKEN_EXPIRE_MINUTES : int
    SECRETE_KEY_VERIFICATION_TOKEN : str
    SUPER_ADMIN_USERNAME : str
    SUPER_ADMIN_PASSWORD : str
    SQS_QUEUE : str
    AWS_ACCESS_KEY_ID : str
    AWS_SECRET_ACCESS_KEY : str
    AWS_REGION : str

settings = Settings()