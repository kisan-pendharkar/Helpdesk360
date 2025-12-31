from sqlalchemy import Column, String, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from database import Base

class ProblemStatus(str, enum.Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    KNOWN_ERROR = "known_error"
    RESOLVED = "resolved"
    CLOSED = "closed"

class ProblemPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Problem(Base):
    __tablename__ = "problems"
    
    problem_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    problem_number = Column(String(20), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(SQLEnum(ProblemStatus), default=ProblemStatus.OPEN)
    priority = Column(SQLEnum(ProblemPriority), default=ProblemPriority.MEDIUM)
    category_id = Column(UUID(as_uuid=True))
    root_cause = Column(Text)
    workaround = Column(Text)
    permanent_solution = Column(Text)
    assigned_to = Column(UUID(as_uuid=True))
    created_by = Column(UUID(as_uuid=True))
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

class ProblemTicket(Base):
    __tablename__ = "problem_tickets"
    
    problem_id = Column(UUID(as_uuid=True), primary_key=True)
    ticket_id = Column(UUID(as_uuid=True), primary_key=True)
