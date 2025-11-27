from datetime import datetime, timedelta, timezone
import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from .auth_models import User

PWD_CTX = CryptContext(schemes=["bcrypt"], deprecated="auto")
JWT_ALG = "HS256"
JWT_SECRET = "CHANGE_ME_SUPER_SECRET"
ACCESS_TTL_MIN = 60

def hash_password(password: str) -> str:
    return PWD_CTX.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return PWD_CTX.verify(password, password_hash)

def create_access_token(*, user: User) -> str:
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user.id),
        "tv": user.token_version,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TTL_MIN)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def decode_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])

def increment_token_version(db: Session, user: User) -> None:
    user.token_version += 1
    db.add(user)
    db.commit()
