from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
import os, hashlib, hmac, base64
from .config import settings
from .database import get_db
from .models import User

def hash_password(password: str) -> str:
    salt=os.urandom(16)
    digest=hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 210_000)
    return "pbkdf2_sha256$210000$"+base64.b64encode(salt).decode()+"$"+base64.b64encode(digest).decode()

def verify_password(password: str, stored: str) -> bool:
    try:
        algo, rounds, salt_b64, digest_b64 = stored.split("$", 3)
        salt=base64.b64decode(salt_b64); expected=base64.b64decode(digest_b64)
        actual=hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False

def create_token(user_id:int):
    return jwt.encode({"sub":str(user_id),"exp":datetime.now(timezone.utc)+timedelta(days=30)}, settings.jwt_secret, algorithm="HS256")
def current_user(authorization: str|None=Header(default=None), db: Session=Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "): raise HTTPException(401,"Missing token")
    try: uid=int(jwt.decode(authorization.split(" ",1)[1], settings.jwt_secret, algorithms=["HS256"])["sub"])
    except (JWTError, KeyError, ValueError): raise HTTPException(401,"Invalid token")
    u=db.get(User, uid)
    if not u or u.is_deleted: raise HTTPException(401,"User unavailable")
    return u
