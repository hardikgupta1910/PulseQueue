

from datetime import datetime, timedelta,timezone
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context=CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


def hash_password(password:str)->str:
    return pwd_context.hash(password)


def verify_password(plain_password:str, password_hash:str)->bool:
    return pwd_context.verify(plain_password,password_hash)


def create_access_token(user_id: int, role:int):
    expire=datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)


    payload={
        "sub":str(user_id),
        "role":role,
        "exp":expire,

    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )

def decode_access_token(token:str)->dict:
    return jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITHM]
    )


__all__=[
    "hash_password",
    "create_access_token",
    "decode_access_token",
    "JWTError",
]