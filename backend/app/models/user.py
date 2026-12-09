from curses import ACS_DIAMOND
import enum
from datetime import datetime
from os import name
from re import S
import string
from turtle import st
from sqlalchemy import BigInteger, DateTime,Enum, String,func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UserRole(str,enum.Enum):
    USER="USER"
    ADMIN="ADMIN"



class User(Base):
    __tablename__="users"

    id:Mapped[int]=mapped_column(BigInteger,primary_key=True, autoincrement=True)
    username:Mapped[str]=mapped_column(String(50), unique=True, nullable=False)
    email:Mapped[str]=mapped_column(String(255),unique=True, nullable=False)
    password_hash:Mapped[str]=mapped_column(String(255), nullable=False)
    role:Mapped[str]=mapped_column(Enum(UserRole,name="user_role"), default=UserRole.USER ,nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime,server_default=func.now(),nullable=False)

