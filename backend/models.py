"""Pydantic models for the Disaster Chatbot API."""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChatMessage(BaseModel):
    message: str
    disaster_type: Optional[str] = None
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    disaster_type: Optional[str] = None
    intent: Optional[str] = None
    suggestions: List[str] = []
    timestamp: str = ""

    def __init__(self, **data):
        super().__init__(**data)
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class DisasterAlert(BaseModel):
    id: str
    title: str
    disaster_type: str
    severity: str  # low, moderate, high, critical
    location: str
    description: str
    timestamp: str
    source: str
    coordinates: Optional[dict] = None


class EmergencyContact(BaseModel):
    name: str
    number: str
    description: str
    available: str = "24/7"


class SafetyGuideline(BaseModel):
    phase: str  # before, during, after
    guidelines: List[str]


class ReliefInfo(BaseModel):
    category: str
    details: List[str]
