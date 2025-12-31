from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from database import Base

class TicketStatus(str, enum.Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class TicketPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TicketChannel(str, enum.Enum):
    EMAIL = "email"
    PORTAL = "portal"
    PHONE = "phone"
    CHAT = "chat"
    API = "api"

class Ticket(Base):
    __tablename__ = "tickets"
    
    ticket_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_number = Column(String(20), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(SQLEnum(TicketStatus), default=TicketStatus.OPEN, index=True)
    priority = Column(SQLEnum(TicketPriority), default=TicketPriority.MEDIUM, index=True)
    category_id = Column(UUID(as_uuid=True), index=True)
    subcategory_id = Column(UUID(as_uuid=True))
    requester_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    assigned_to = Column(UUID(as_uuid=True), index=True)
    assigned_group_id = Column(UUID(as_uuid=True))
    channel = Column(SQLEnum(TicketChannel), default=TicketChannel.PORTAL)
    impact = Column(String(20))
    urgency = Column(String(20))
    sla_due_date = Column(DateTime)
    resolution_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime)
    closed_at = Column(DateTime)
    
    def to_dict(self):
        return {
            "ticket_id": str(self.ticket_id),
            "ticket_number": self.ticket_number,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "priority": self.priority.value,
            "category_id": str(self.category_id) if self.category_id else None,
            "requester_id": str(self.requester_id),
            "assigned_to": str(self.assigned_to) if self.assigned_to else None,
            "channel": self.channel.value,
            "impact": self.impact,
            "urgency": self.urgency,
            "sla_due_date": self.sla_due_date.isoformat() if self.sla_due_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None
        }

class TicketComment(Base):
    __tablename__ = "ticket_comments"
    
    comment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey('tickets.ticket_id'), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    comment = Column(Text, nullable=False)
    is_internal = Column(String(10), default="false")
    created_at = Column(DateTime, default=datetime.utcnow)

class TicketAttachment(Base):
    __tablename__ = "ticket_attachments"
    
    attachment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey('tickets.ticket_id'), nullable=False)
    file_name = Column(String(255))
    file_path = Column(String(500))
    file_size = Column(Integer)
    mime_type = Column(String(100))
    uploaded_by = Column(UUID(as_uuid=True))
    uploaded_at = Column(DateTime, default=datetime.utcnow)

class Category(Base):
    __tablename__ = "categories"
    
    category_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    parent_category_id = Column(UUID(as_uuid=True))
    description = Column(Text)
    auto_assign_group_id = Column(UUID(as_uuid=True))
    is_active = Column(String(10), default="true")
    icon = Column(String(50))

class AssignmentRule(Base):
    __tablename__ = "assignment_rules"
    
    rule_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    priority = Column(Integer, default=100)
    conditions = Column(Text)  # JSON string
    assign_to_type = Column(String(20))
    assign_to_id = Column(UUID(as_uuid=True))
    is_active = Column(String(10), default="true")

class SLAPolicy(Base):
    __tablename__ = "sla_policies"
    
    sla_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    priority = Column(SQLEnum(TicketPriority))
    response_time_minutes = Column(Integer)
    resolution_time_minutes = Column(Integer)
    is_active = Column(String(10), default="true")

class TechnicianGroup(Base):
    __tablename__ = "technician_groups"
    
    group_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    email = Column(String(255))
    is_active = Column(String(10), default="true")

class GroupMember(Base):
    __tablename__ = "group_members"
    
    group_id = Column(UUID(as_uuid=True), primary_key=True)
    user_id = Column(UUID(as_uuid=True), primary_key=True)
    is_lead = Column(String(10), default="false")
