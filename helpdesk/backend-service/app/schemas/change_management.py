from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ChangeRequestCreate(BaseModel):
    title: str
    description: str
    change_type: str
    priority: str = "medium"
    risk_level: str = "medium"
    impact_assessment: str
    rollback_plan: str
    implementation_plan: str
    category_id: Optional[str] = None
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None

class ChangeRequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    risk_level: Optional[str] = None
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None

class ChangeRequestResponse(BaseModel):
    change_id: str
    change_number: str
    title: str
    description: Optional[str]
    change_type: str
    status: str
    priority: str
    risk_level: str
    requester_id: str
    scheduled_start: Optional[str]
    scheduled_end: Optional[str]
    cab_review_required: bool
    cab_review_date: Optional[str]
    cab_decision: Optional[str]
    created_at: Optional[str]

class CABReviewCreate(BaseModel):
    decision: str
    comments: Optional[str] = None
