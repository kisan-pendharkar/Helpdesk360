from sqlalchemy import Column, String, DateTime, Text, Integer, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from database import Base

class ArticleStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

class KnowledgeArticle(Base):
    __tablename__ = "knowledge_articles"
    
    article_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    category_id = Column(UUID(as_uuid=True))
    status = Column(SQLEnum(ArticleStatus), default=ArticleStatus.DRAFT)
    view_count = Column(Integer, default=0)
    helpful_count = Column(Integer, default=0)
    not_helpful_count = Column(Integer, default=0)
    keywords = Column(Text)
    author_id = Column(UUID(as_uuid=True))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime)

class KBCategory(Base):
    __tablename__ = "kb_categories"
    
    category_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    parent_category_id = Column(UUID(as_uuid=True))
    icon = Column(String(50))
    display_order = Column(Integer)
    description = Column(Text)

class ArticleAttachment(Base):
    __tablename__ = "article_attachments"
    
    attachment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    article_id = Column(UUID(as_uuid=True), nullable=False)
    file_name = Column(String(255))
    file_path = Column(String(500))
