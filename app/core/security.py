from passlib.context import CryptContext
from jose import jwt 
from datetime import datetime , timedelta, timezone

from app.core.config import settings


password_context = CryptContext(schemes=[settings.HASHING_ALGO])


def get_hashed_password(password: str) -> str:
    """
    This function takes a plain text password as input and returns a hashed version of the password using the Passlib library. The hashing algorithm used is defined in the application settings. This is a crucial step in ensuring that user passwords are stored securely in the database, as it prevents the actual passwords from being exposed in case of a data breach.
    
    :param password: The plain text password to be hashed
    :type password: str
    :return: The hashed password
    :rtype: str
    """
    hashed = password_context.hash(password)
    return hashed


def verify_password(password: str, hashed_pass: str) -> bool:
    """
    This function verifies whether a given plain text password matches a previously hashed password. It uses the Passlib library's verify method to compare the two. This is typically used during the login process to authenticate users by checking if the password they entered matches the hashed password stored in the database.
    
    :param password: The plain text password to be verified
    :type password: str
    :param hashed_pass: The hashed password to compare against
    :type hashed_pass: str
    :return: True if the passwords match, False otherwise
    :rtype: bool
    """
    return password_context.verify(password, hashed_pass)


def create_access_token(payload : dict, expires_delta: int = None) -> str:
    """
    This function creates a JSON Web Token (JWT) for access authentication. It takes a payload containing user information and an optional expiration time. If no expiration time is provided, it defaults to a predefined duration specified in the application settings. The token is encoded using a secret key and a specified algorithm, and it includes an expiration claim to ensure that the token is only valid for a certain period. This token can then be used for authenticating API requests.
    
    :param payload: The payload containing user information
    :type payload: dict
    :param expires_delta: The expiration time for the token
    :type expires_delta: int
    :return: The encoded JWT
    :rtype: str
    """
    if expires_delta is not None:
        expires_delta = datetime.now(timezone.utc) + expires_delta
    else:
        expires_delta = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload.update({"exp": expires_delta})
    payload.update({"type": "access"})
    encoded_jwt = jwt.encode(payload, settings.SECRET_KEY_ACCESS_TOKEN, settings.TOKEN_ENCODE_ALGORITHM)
    return encoded_jwt


def create_refresh_token(payload : dict, expires_delta: int = None) -> str:
    """
    This function creates a JSON Web Token (JWT) for refresh authentication. Similar to the create_access_token function, it takes a payload and an optional expiration time. If no expiration time is provided, it defaults to a predefined duration specified in the application settings for refresh tokens. The token is encoded using a different secret key than the access token, and it includes an expiration claim. This refresh token can be used to obtain a new access token when the original access token expires, allowing for continued authentication without requiring the user to log in again.
    
    :param payload: The payload containing user information
    :type payload: dict
    :param expires_delta: The expiration time for the token
    :type expires_delta: int
    :return: The encoded JWT
    :rtype: str
    """
    if expires_delta is not None:
        expires_delta = datetime.now(timezone.utc) + expires_delta
    else:
        expires_delta = datetime.now(timezone.utc) + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)

    payload.update({"exp": expires_delta})
    payload.update({"type": "refresh"})
    encoded_jwt = jwt.encode(payload, settings.SECRET_KEY_REFRESH_TOKEN, settings.TOKEN_ENCODE_ALGORITHM)
    return encoded_jwt


def create_verification_token(email: str) -> str:
    """
    This function creates a JSON Web Token (JWT) for email verification. It takes an email address and creates a token that expires after a short period. This token can be used to verify the user's email address.
    
    :param email: user email address to be included in the token
    :type email: str
    :return: The encoded JWT
    :rtype: str
    """
    expiry_time = datetime.now(timezone.utc) + timedelta(minutes=1)

    payload = {"email":email, "exp": expiry_time}

    verification_token = jwt.encode(payload, settings.SECRETE_KEY_VERIFICATION_TOKEN, settings.TOKEN_ENCODE_ALGORITHM)

    return verification_token


def decode_token(token : str) -> dict :
    """
    This function decodes a given JSON Web Token (JWT) to extract the user information contained within it. It uses the secret key and algorithm defined in the application settings to decode the token. The decoded information typically includes the username, role, user ID, and email of the user. This function is essential for validating incoming requests that include a JWT, allowing the application to identify the user making the request and their associated permissions.
    
    :param token: access token to be decoded
    :type token: str
    :return: The decoded user information
    :rtype: dict
    """
    user = jwt.decode(token, settings.SECRET_KEY_ACCESS_TOKEN, settings.TOKEN_ENCODE_ALGORITHM)
    return {"username":user['username'], "role":user['role'], "user_id": user["user_id"], "email" : user["email"]}

def decode_refresh_token(token : str) -> dict :
    """
    This function decodes a given refresh JSON Web Token (JWT) to extract the user information contained within it. It uses the secret key and algorithm defined in the application settings for refresh tokens to decode the token. The decoded information typically includes the username, role, user ID, and email of the user. This function is essential for validating incoming requests that include a refresh JWT, allowing the application to identify the user making the request and their associated permissions when they are trying to obtain a new access token.
    
    :param token: refresh token to be decoded
    :type token: str
    :return: The decoded user information
    :rtype: dict
    """
    user = jwt.decode(token, settings.SECRET_KEY_REFRESH_TOKEN, settings.TOKEN_ENCODE_ALGORITHM)
    return {"username":user['username'], "role":user['role'], "user_id": user["user_id"], "email" : user["email"]}