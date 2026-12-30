import os
from datetime import datetime, timedelta, timezone
import jwt
import pymysql
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash

from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError

from database import get_connection

router = APIRouter()

password_hasher = PasswordHash.recommended()
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = "HS256"
TOKEN_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)) -> int:
    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except (InvalidTokenError, KeyError, ValueError):
        raise credentials_error


def require_admin(user_id: int = Depends(get_current_user)) -> int:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT role FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
    finally:
        conn.close()
    if row is None or row["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user_id


@router.post("/register", status_code=201)
def register(request: RegisterRequest):
    hashed = password_hasher.hash(request.password)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (request.name, request.email, hashed))
            user_id = cur.lastrowid
        conn.commit()
        return {"id": user_id, "name": request.name, "email": request.email}
    except pymysql.err.IntegrityError:
        conn.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, password_hash FROM users WHERE email = %s",
                (form.username,),   # the form calls the email field "username"
            )
            user = cur.fetchone()
    finally:
        conn.close()

    if user is None or not password_hasher.verify(form.password, user["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {"access_token": create_access_token(user["id"]), "token_type": "bearer"}
