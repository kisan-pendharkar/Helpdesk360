from pydantic import BaseModel
from typing import Optional, List

class ArticleCreate(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    category_id: Optional[str] = None
    keywords: Optional[str] = None
    status: str = "draft"

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    category_id: Optional[str] = None
    keywords: Optional[str] = None
    status: Optional[str] = None

class ArticleResponse(BaseModel):
    article_id: str
    title: str
    content: str
    summary: Optional[str]
    category_id: Optional[str]
    status: str
    view_count: int
    helpful_count: int
    not_helpful_count: int
    keywords: Optional[str]
    author_id: str
    created_at: Optional[str]
    published_at: Optional[str]

class SearchResponse(BaseModel):
    total: int
    articles: List[dict]
    page: int
    pages: int

class CategoryResponse(BaseModel):
    category_id: str
    name: str
    parent_category_id: Optional[str]
    icon: Optional[str]
    display_order: Optional[int]
    description: Optional[str]
