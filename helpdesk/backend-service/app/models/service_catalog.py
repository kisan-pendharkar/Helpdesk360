from sqlalchemy import Column, String, DateTime, Text, Integer, DECIMAL, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from database import Base

class ItemCategory(str, enum.Enum):
    HARDWARE = "hardware"
    SOFTWARE = "software"
    SERVICE = "service"
    ACCESS = "access"

class RequestStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class ServiceCatalogItem(Base):
    __tablename__ = "service_catalog_items"
    
    item_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(SQLEnum(ItemCategory))
    icon_url = Column(String(500))
    is_active = Column(String(10), default="true")
    requires_approval = Column(String(10), default="false")
    estimated_delivery_days = Column(Integer)
    cost = Column(DECIMAL(10, 2))
    form_fields = Column(Text)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow)

class ServiceRequest(Base):
    __tablename__ = "service_requests"
    
    request_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    request_number = Column(String(20), unique=True, nullable=False)
    item_id = Column(UUID(as_uuid=True), nullable=False)
    requester_id = Column(UUID(as_uuid=True), nullable=False)
    status = Column(SQLEnum(RequestStatus), default=RequestStatus.DRAFT)
    priority = Column(String(20), default="medium")
    justification = Column(Text)
    quantity = Column(Integer, default=1)
    custom_fields = Column(Text)  # JSON
    assigned_to = Column(UUID(as_uuid=True))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

class ApprovalWorkflow(Base):
    __tablename__ = "approval_workflows"
    
    workflow_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    item_id = Column(UUID(as_uuid=True))
    approval_levels = Column(Text)  # JSON
    is_active = Column(String(10), default="true")

class Approval(Base):
    __tablename__ = "approvals"
    
    approval_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    request_id = Column(UUID(as_uuid=True), nullable=False)
    request_type = Column(String(50), default="service_request")
    approver_id = Column(UUID(as_uuid=True), nullable=False)
    approval_level = Column(Integer)
    status = Column(String(20), default="pending")
    comments = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    responded_at = Column(DateTime)
