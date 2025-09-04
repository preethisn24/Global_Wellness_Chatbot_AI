# models.py
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)              # integer 1-120
    gender = Column(String(20), nullable=True)         # "Male", "Female", "Other" or None
    language = Column(String(50), nullable=False)
    font_size = Column(Integer, nullable=False, default=14)  # user preference
    created_at = Column(DateTime(timezone=True), server_default=func.now())
