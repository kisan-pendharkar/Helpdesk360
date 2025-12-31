from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CatalogItemResponse(BaseModel):
    item_id: str
    name: str
    description: Optional[str]
    category: str
    icon_url: Optional[str]
    requires_approval: bool
    estimated_delivery_days: Optional[int]
    cost: Optional[float]

class ServiceRequestCreate(BaseModel):
    item_id: str
    justification: str
    quantity: int = 1
    custom_fields: Optional[dict] = None
    priority: str = "medium"

class ServiceRequestResponse(BaseModel):
    request_id: str
    request_number: str
    item_id: str
    requester_id: str
    status: str
    priority: str
    justification: Optional[str]
    quantity: int
    created_at: datetime

class ApprovalDecision(BaseModel):
    decision: str
    comments: Optional[str] = None
