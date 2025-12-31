from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

class TicketCreate(BaseModel):
    title: str
    description: str
    category_id: Optional[str] = None
    priority: str = "medium"
    urgency: Optional[str] = "medium"
    impact: Optional[str] = "medium"
    channel: str = "portal"
    
    @validator('title')
    def title_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        return v
    
    @validator('category_id', pre=True)
    def validate_category_id(cls, v):
        """Convert empty string to None for UUID fields"""
        if v == '' or v is None:
            return None
        return v

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    resolution_notes: Optional[str] = None
    category_id: Optional[str] = None
    
    @validator('assigned_to', 'category_id', pre=True)
    def validate_uuid_fields(cls, v):
        """Convert empty string to None for UUID fields"""
        if v == '' or v is None:
            return None
        return v

class TicketResponse(BaseModel):
    ticket_id: str
    ticket_number: str
    title: str
    description: Optional[str]
    status: str
    priority: str
    category_id: Optional[str]
    requester_id: str
    assigned_to: Optional[str]
    channel: str
    impact: Optional[str]
    urgency: Optional[str]
    sla_due_date: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]
    resolved_at: Optional[str]

class CommentCreate(BaseModel):
    comment: str
    is_internal: bool = False

class CommentResponse(BaseModel):
    comment_id: str
    ticket_id: str
    user_id: str
    comment: str
    is_internal: bool
    created_at: datetime

class CategoryResponse(BaseModel):
    category_id: str
    name: str
    description: Optional[str]
    parent_category_id: Optional[str]
    icon: Optional[str]