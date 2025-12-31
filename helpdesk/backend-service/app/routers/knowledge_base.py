from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime

from database import get_db
from models.knowledge_base import KnowledgeArticle, KBCategory, ArticleStatus
from schemas.knowledge_base import (
    ArticleCreate, ArticleUpdate, ArticleResponse,
    CategoryResponse, SearchResponse
)
from utils.security import get_current_user, require_role
from services.search_service import SearchService

router = APIRouter(prefix="/api/articles", tags=["Knowledge Base"])
search_service = SearchService()

@router.post("", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
    article_data: ArticleCreate,
    current_user: dict = Depends(require_role(["admin", "manager", "technician"])),
    db: Session = Depends(get_db)
):
    """Create a new knowledge article"""
    article = KnowledgeArticle(
        title=article_data.title,
        content=article_data.content,
        summary=article_data.summary,
        category_id=article_data.category_id,
        keywords=article_data.keywords,
        status=article_data.status,
        author_id=current_user['sub']
    )
    
    if article_data.status == ArticleStatus.PUBLISHED:
        article.published_at = datetime.utcnow()
    
    db.add(article)
    db.commit()
    db.refresh(article)
    
    # Index in Elasticsearch if published
    if article.status == ArticleStatus.PUBLISHED:
        search_service.index_article({
            "article_id": str(article.article_id),
            "title": article.title,
            "content": article.content,
            "summary": article.summary,
            "keywords": article.keywords,
            "status": article.status.value,
            "category_id": str(article.category_id) if article.category_id else None,
            "published_at": article.published_at.isoformat() if article.published_at else None
        })
    
    return ArticleResponse(
        article_id=str(article.article_id),
        title=article.title,
        content=article.content,
        summary=article.summary,
        category_id=str(article.category_id) if article.category_id else None,
        status=article.status.value,
        view_count=article.view_count,
        helpful_count=article.helpful_count,
        not_helpful_count=article.not_helpful_count,
        keywords=article.keywords,
        author_id=str(article.author_id),
        created_at=article.created_at.isoformat() if article.created_at else None,
        published_at=article.published_at.isoformat() if article.published_at else None
    )

@router.get("/search", response_model=SearchResponse)
async def search_articles(
    query: str = Query(..., min_length=1),
    category_id: Optional[str] = None,
    page: int = 1,
    limit: int = 10
):
    """Search knowledge articles"""
    results = search_service.search_articles(
        query=query,
        category_id=category_id,
        page=page,
        size=limit
    )
    
    total_pages = (results['total'] + limit - 1) // limit
    
    return SearchResponse(
        total=results['total'],
        articles=results['articles'],
        page=page,
        pages=total_pages
    )

@router.get("", response_model=List[ArticleResponse])
async def get_articles(
    status: Optional[ArticleStatus] = None,
    category_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get list of articles"""
    query = db.query(KnowledgeArticle)
    
    if status:
        query = query.filter(KnowledgeArticle.status == status)
    else:
        query = query.filter(KnowledgeArticle.status == ArticleStatus.PUBLISHED)
    
    if category_id:
        query = query.filter(KnowledgeArticle.category_id == category_id)
    
    articles = query.order_by(desc(KnowledgeArticle.created_at)).offset(skip).limit(limit).all()
    
    return [
        ArticleResponse(
            article_id=str(a.article_id),
            title=a.title,
            content=a.content,
            summary=a.summary,
            category_id=str(a.category_id) if a.category_id else None,
            status=a.status.value,
            view_count=a.view_count,
            helpful_count=a.helpful_count,
            not_helpful_count=a.not_helpful_count,
            keywords=a.keywords,
            author_id=str(a.author_id),
            created_at=a.created_at.isoformat() if a.created_at else None,
            published_at=a.published_at.isoformat() if a.published_at else None
        )
        for a in articles
    ]

@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: str,
    db: Session = Depends(get_db)
):
    """Get article by ID and increment view count"""
    article = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.article_id == article_id
    ).first()
    
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    
    # Increment view count
    article.view_count += 1
    db.commit()
    
    return ArticleResponse(
        article_id=str(article.article_id),
        title=article.title,
        content=article.content,
        summary=article.summary,
        category_id=str(article.category_id) if article.category_id else None,
        status=article.status.value,
        view_count=article.view_count,
        helpful_count=article.helpful_count,
        not_helpful_count=article.not_helpful_count,
        keywords=article.keywords,
        author_id=str(article.author_id),
        created_at=article.created_at.isoformat() if article.created_at else None,
        published_at=article.published_at.isoformat() if article.published_at else None
    )

@router.post("/{article_id}/feedback")
async def record_feedback(
    article_id: str,
    helpful: bool,
    db: Session = Depends(get_db)
):
    """Record article feedback"""
    article = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.article_id == article_id
    ).first()
    
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found"
        )
    
    if helpful:
        article.helpful_count += 1
    else:
        article.not_helpful_count += 1
    
    db.commit()
    
    return {"success": True, "message": "Feedback recorded"}

@router.get("/categories/list", response_model=List[CategoryResponse])
async def get_categories(db: Session = Depends(get_db)):
    """Get all knowledge base categories"""
    categories = db.query(KBCategory).order_by(KBCategory.display_order).all()
    
    return [
        CategoryResponse(
            category_id=str(cat.category_id),
            name=cat.name,
            parent_category_id=str(cat.parent_category_id) if cat.parent_category_id else None,
            icon=cat.icon,
            display_order=cat.display_order,
            description=cat.description
        )
        for cat in categories
    ]
