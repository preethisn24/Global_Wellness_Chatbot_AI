# main.py
import os, random, string
from datetime import datetime, timedelta
from typing import Optional, Dict

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi_mail import FastMail, MessageSchema

from sqlalchemy.orm import Session

from database import Base, engine, get_db
import models, schemas
from security import hash_password, verify_password, create_access_token, decode_token
from email_conf import settings, conf

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Wellness API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory OTP store for dev
otp_store: Dict[str, Dict[str, datetime]] = {}

async def send_otp_email(email: str, otp: str):
    fm = FastMail(conf)
    msg = MessageSchema(
        subject="Your Password Reset OTP",
        recipients=[email],
        body=f"Your OTP is: {otp}. It expires in 10 minutes.",
        subtype="plain"
    )
    await fm.send_message(msg)

def extract_token(token_header: Optional[str], authorization: Optional[str]) -> Optional[str]:
    if token_header:
        return token_header
    if authorization:
        parts = authorization.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1]
    return None

def require_user_email(token: Optional[str]) -> str:
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    sub = decode_token(token)
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return sub

@app.post("/register", status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = models.User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hash_password(user.password),
        age=user.age,
        gender=user.gender,
        language=user.language,
        font_size=user.font_size or 14
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully"}

@app.post("/login")
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token(sub=user.email)
    return {"token": token}

@app.post("/forgot-password")
async def forgot_password(payload: schemas.OTPRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    otp = ''.join(random.choices(string.digits, k=6))
    otp_store[payload.email] = {"otp": otp, "expires": datetime.utcnow() + timedelta(minutes=10)}
    background_tasks.add_task(send_otp_email, payload.email, otp)
    return {"message": "OTP sent to your email"}

@app.post("/reset-password")
def reset_password(payload: schemas.OTPVerify, db: Session = Depends(get_db)):
    rec = otp_store.get(payload.email)
    if not rec or rec["otp"] != payload.otp or datetime.utcnow() > rec["expires"]:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    del otp_store[payload.email]
    return {"message": "Password reset successfully"}

@app.get("/get-profile", response_model=schemas.UserOut)
def get_profile(token: Optional[str] = Header(None), authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    jwt_token = extract_token(token, authorization)
    email = require_user_email(jwt_token)
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return schemas.UserOut(
        full_name=user.full_name,
        email=user.email,
        age=user.age,
        gender=user.gender,
        language=user.language,
        font_size=user.font_size
    )

@app.post("/update-profile")
def update_profile(payload: schemas.UserUpdate, token: Optional[str] = Header(None), authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    jwt_token = extract_token(token, authorization)
    email = require_user_email(jwt_token)
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.age is not None:
        user.age = payload.age
    if payload.gender is not None:
        user.gender = payload.gender
    if payload.language is not None:
        user.language = payload.language
    if payload.font_size is not None:
        user.font_size = payload.font_size
    db.commit()
    return {"message": "Profile updated successfully"}

@app.get("/health")
def health():
    return {"status": "ok"}
