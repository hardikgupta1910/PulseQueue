
from datetime import datetime 
from typing import Any, Literal

from pydantic import BaseModel, Field




TaskType=Literal["TEXT_PROCESSING", "FILE_PROCESSING", "REPOST_PROCESSING"]
JobStatus=Literal["PENDING","PROCESSING","SUCCESS","FAILED","CANCELLED"]


class TextProcessingPayload(BaseModel):
    text:str=Field(min_length=1,max_length=100000)

class ReportGenerationPayload(BaseModel):
    title:str= Field(min_length=1, max_length=200)
    metrics:dict[str|float]=Field(min_length=1)
    notes:str|None=Field(default=None, max_length=2000)

class JobCreate(BaseModel):
    task_type:TaskType
    indempotency_key:str=Field(min_length=8, max_length=255)
    Payload: dict[str, Any]

class JobResponse(BaseModel):
    id:str
    task_type:str
    status:JobStatus
    retry_count:int
    created_at:datetime|None
    completed_at:datetime | None
    result:dict[str,Any]|None
    error_message:str|None

    model_config={"from_attributes":True}



class JobListResponse(BaseModel):
    items: list[JobResponse]
    page:int
    page_size: int
    total:int
    total_pages:int


class JobStatsResponse(BaseModel):
    total:int
    pending:int
    processing:int
    success:int
    failed:int
    cancelled:int
