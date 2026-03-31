from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    MONGODB_URL : str
    REDIS_HOST : str
    REDIS_PORT : int
    CELERY_BROKER : str
    CELERY_BACKEND : str
    MAIL_USERNAME : str
    MAIL_PASSWORD : str
    MAIL_FROM : str
    MAIL_PORT : int
    MAIL_SERVER : str 
    MAIL_FROM_NAME : str 
    MAIL_TLS : bool = False
    MAIL_SSL : bool = True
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


settings = Settings()