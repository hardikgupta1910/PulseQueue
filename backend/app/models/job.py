from sqlalchemy import UniqueConstraint
import enum
import uuid
from venv import create

from annotated_types import T
from sqlalchemy import BigInteger, Integer, String, Enum, Text, func, DateTime,JSON
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.mssql import LONGTEXT
from datetime import datetime

from app.database import Base

class JobStatus(str, enum.Enum):
    PENDING="PENDING"
    PROCESSING="PROCESSING"
    SUCCESS="SUCCESS"
    FAILED="FAILED"
    CANCELLED="CANCELLED"


class Job(Base):
    id:Mapped[str]=mapped_column(String(36),primary_key=True,nullable=False,default=lambda:str(uuid.uuid4))
    task_type:Mapped[str]=mapped_column(String(50),nullable=False)
    payload:Mapped[dict]=mapped_column(JSON,nullable=False)
    status:Mapped[JobStatus]=mapped_column(Enum(JobStatus,name="job_status"), default=JobStatus.PENDING,nullable=False, index=True)
    result:Mapped[dict|None]=mapped_column(JSON, nullable=True)
    error_message:Mapped[str|None]=mapped_column(Text,nullable=True)

    retry_count:Mapped[int]=mapped_column(Integer, default=0, nullable=False)

    idempotency_key: Mapped[str|None]=mapped_column(String(255), nullable=False)

    create_at:Mapped[datetime]=mapped_column(DateTime, server_default=func.now(), nullable=False, index=True)

    started_at:Mapped[datetime|None]=mapped_column(DateTime, nullable=True)
    completed_at:Mapped[datetime|None]=mapped_column(DateTime, nullable=True)

    __table_args__=()



Job.__table_args__ = (
    UniqueConstraint(
        "user_id",
        "idempotency_key",
        name="uq_user_idempotency_key",
    ),
)