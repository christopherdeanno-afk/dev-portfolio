from __future__ import annotations
import os, secrets
from pathlib import Path
from passlib.context import CryptContext
from starlette.middleware.sessions import SessionMiddleware
pwd_context=CryptContext(schemes=['bcrypt'], deprecated='auto')

def load_env_file(path:Path):
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.strip().startswith('#'):
                k,v=line.split('=',1); os.environ.setdefault(k.strip(),v.strip())

def verify_password(password:str, hashed:str)->bool:
    if not hashed: return False
    return pwd_context.verify(password, hashed)

def hash_password(password:str)->str:
    return pwd_context.hash(password)
