from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import time

class Command(BaseModel):
    id: str
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class Query(BaseModel):
    id: str
    query_name: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class Event(BaseModel):
    id: str
    event_type: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class Response(BaseModel):
    id: str
    correlation_id: str
    data: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class Error(BaseModel):
    id: str
    correlation_id: str
    error_code: str
    message: str
    timestamp: float = Field(default_factory=time.time)

class Notification(BaseModel):
    id: str
    level: str  # e.g., INFO, WARNING, CRITICAL
    message: str
    timestamp: float = Field(default_factory=time.time)
