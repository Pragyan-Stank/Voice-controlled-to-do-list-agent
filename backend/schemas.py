from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TaskBase(BaseModel):
    title: str
    status: str = "pending"

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None

class Task(TaskBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class VoiceResponse(BaseModel):
    transcription: str
    confidence: float
    parsed_intent: str
    execution_result: str
    log: str
