# security.py
import os
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = os.getenv("JWT_SECRET", "change_this_to_a_long_random_string")
JWT_ISSUER = os.getenv("JWT_ISSUER", "wellness-api")
JWT_EXP_MINUTES = int(os.getenv("JWT_EXP_MINUTES", "60"))
ALGORITHM = "HS256"

def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(sub: str, minutes: int = None) -> str:
    now = datetime.utcnow()
    expire = now + timedelta(minutes=(minutes or JWT_EXP_MINUTES))
    payload = {
        "iss": JWT_ISSUER,
        "sub": sub,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)

def decode_token(token: str) -> str | None:
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM], issuer=JWT_ISSUER)
        return decoded.get("sub")
    except JWTError:
        return None
