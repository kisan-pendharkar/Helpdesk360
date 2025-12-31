from sqlalchemy import Column, String, DateTime, Text, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from database import Base

class ChangeType(str, enum.Enum):
    STANDARD = "standard"
    NORMAL = "normal"
    EMERGENCY = "emergency"

class ChangeStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    REVIEW = "review"
    APPROVED = "approved"
    REJECTED = "rejected"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class ChangePriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class ChangeRequest(Base):
    __tablename__ = "change_requests"
    
    change_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    change_number = Column(String(20), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    change_type = Column(SQLEnum(ChangeType), default=ChangeType.NORMAL)
    status = Column(SQLEnum(ChangeStatus), default=ChangeStatus.DRAFT)
    priority = Column(SQLEnum(ChangePriority), default=ChangePriority.MEDIUM)
    risk_level = Column(SQLEnum(RiskLevel), default=RiskLevel.MEDIUM)
    impact_assessment = Column(Text)
    rollback_plan = Column(Text)
    implementation_plan = Column(Text)
    requester_id = Column(UUID(as_uuid=True), nullable=False)
    assigned_to = Column(UUID(as_uuid=True))
    category_id = Column(UUID(as_uuid=True))
    scheduled_start = Column(DateTime)
    scheduled_end = Column(DateTime)
    actual_start = Column(DateTime)
    actual_end = Column(DateTime)
    cab_review_required = Column(Boolean, default=True)
    cab_review_date = Column(DateTime)
    cab_decision = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CABMember(Base):
    __tablename__ = "cab_members"
    
    cab_member_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    role = Column(String(100))
    is_active = Column(Boolean, default=True)

class CABReview(Base):
    __tablename__ = "cab_reviews"
    
    review_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    change_id = Column(UUID(as_uuid=True), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), nullable=False)
    decision = Column(String(20))
    comments = Column(Text)
    reviewed_at = Column(DateTime, default=datetime.utcnow)
