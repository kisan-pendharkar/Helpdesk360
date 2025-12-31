from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from uuid import uuid4
import logging

from database import get_db
from models.ticket import Category, Ticket
from schemas.category import (
    CategoryCreate, CategoryUpdate, CategoryResponse,
    CategoryTreeResponse, BulkCategoryCreate, BulkDeleteResponse
)
from utils.security import get_current_user, require_role

router = APIRouter(prefix="/api/categories", tags=["Categories"])
logger = logging.getLogger(__name__)

# ============================================================================
# PUBLIC ENDPOINTS (Read Only)
# ============================================================================

@router.get("", response_model=List[CategoryResponse])
async def get_categories(
    include_inactive: bool = False,
    parent_only: bool = False,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get all categories (Public - can be accessed by all authenticated users)
    """
    query = db.query(Category)
    
    if not include_inactive:
        query = query.filter(Category.is_active == "true")
    
    if parent_only:
        query = query.filter(Category.parent_category_id == None)
    
    if search:
        query = query.filter(
            or_(
                Category.name.ilike(f"%{search}%"),
                Category.description.ilike(f"%{search}%")
            )
        )
    
    categories = query.order_by(Category.name).all()
    
    return [
        CategoryResponse(
            category_id=str(cat.category_id),
            name=cat.name,
            description=cat.description,
            parent_category_id=str(cat.parent_category_id) if cat.parent_category_id else None,
            icon=cat.icon,
            auto_assign_group_id=str(cat.auto_assign_group_id) if cat.auto_assign_group_id else None,
            is_active=cat.is_active == "true",
            ticket_count=db.query(Ticket).filter(Ticket.category_id == cat.category_id).count()
        )
        for cat in categories
    ]

@router.get("/tree", response_model=List[CategoryTreeResponse])
async def get_category_tree(
    include_inactive: bool = False,
    db: Session = Depends(get_db)
):
    """
    Get categories in tree structure (Public)
    """
    query = db.query(Category)
    
    if not include_inactive:
        query = query.filter(Category.is_active == "true")
    
    categories = query.order_by(Category.name).all()
    
    # Build tree structure
    category_map = {}
    root_categories = []
    
    # First pass: create all nodes
    for cat in categories:
        ticket_count = db.query(Ticket).filter(Ticket.category_id == cat.category_id).count()
        category_map[str(cat.category_id)] = {
            "category_id": str(cat.category_id),
            "name": cat.name,
            "description": cat.description,
            "icon": cat.icon,
            "parent_category_id": str(cat.parent_category_id) if cat.parent_category_id else None,
            "is_active": cat.is_active == "true",
            "ticket_count": ticket_count,
            "children": []
        }
    
    # Second pass: build tree
    for cat_id, cat_data in category_map.items():
        if cat_data["parent_category_id"]:
            parent = category_map.get(cat_data["parent_category_id"])
            if parent:
                parent["children"].append(cat_data)
        else:
            root_categories.append(cat_data)
    
    return root_categories

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: str,
    db: Session = Depends(get_db)
):
    """
    Get category by ID (Public)
    """
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    ticket_count = db.query(Ticket).filter(Ticket.category_id == category_id).count()
    
    return CategoryResponse(
        category_id=str(category.category_id),
        name=category.name,
        description=category.description,
        parent_category_id=str(category.parent_category_id) if category.parent_category_id else None,
        icon=category.icon,
        auto_assign_group_id=str(category.auto_assign_group_id) if category.auto_assign_group_id else None,
        is_active=category.is_active == "true",
        ticket_count=ticket_count
    )

@router.get("/{category_id}/subcategories", response_model=List[CategoryResponse])
async def get_subcategories(
    category_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all subcategories of a category (Public)
    """
    parent = db.query(Category).filter(
        Category.category_id == category_id
    ).first()
    
    if not parent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parent category not found"
        )
    
    subcategories = db.query(Category).filter(
        Category.parent_category_id == category_id,
        Category.is_active == "true"
    ).order_by(Category.name).all()
    
    return [
        CategoryResponse(
            category_id=str(cat.category_id),
            name=cat.name,
            description=cat.description,
            parent_category_id=str(cat.parent_category_id),
            icon=cat.icon,
            auto_assign_group_id=str(cat.auto_assign_group_id) if cat.auto_assign_group_id else None,
            is_active=cat.is_active == "true",
            ticket_count=db.query(Ticket).filter(Ticket.category_id == cat.category_id).count()
        )
        for cat in subcategories
    ]

# ============================================================================
# ADMIN ONLY ENDPOINTS (Create, Update, Delete)
# ============================================================================

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Create a new category (ADMIN ONLY)
    """
    # Check if category with same name exists
    existing = db.query(Category).filter(
        Category.name == category_data.name,
        Category.is_active == "true"
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category '{category_data.name}' already exists"
        )
    
    # Validate parent category if provided
    if category_data.parent_category_id:
        parent = db.query(Category).filter(
            Category.category_id == category_data.parent_category_id
        ).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent category not found"
            )
    
    # Create category
    category = Category(
        category_id=uuid4(),
        name=category_data.name,
        description=category_data.description,
        parent_category_id=category_data.parent_category_id,
        icon=category_data.icon,
        auto_assign_group_id=category_data.auto_assign_group_id,
        is_active="true"
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    
    logger.info(f"Category created: {category.name} by {current_user['email']}")
    
    return CategoryResponse(
        category_id=str(category.category_id),
        name=category.name,
        description=category.description,
        parent_category_id=str(category.parent_category_id) if category.parent_category_id else None,
        icon=category.icon,
        auto_assign_group_id=str(category.auto_assign_group_id) if category.auto_assign_group_id else None,
        is_active=True,
        ticket_count=0
    )

@router.post("/bulk", response_model=List[CategoryResponse])
async def create_categories_bulk(
    bulk_data: BulkCategoryCreate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Create multiple categories at once (ADMIN ONLY)
    
    Example:
    {
        "categories": [
            {"name": "Hardware", "description": "Hardware issues", "icon": "computer"},
            {"name": "Software", "description": "Software issues", "icon": "apps"}
        ]
    }
    """
    created_categories = []
    errors = []
    
    for cat_data in bulk_data.categories:
        try:
            # Check if exists
            existing = db.query(Category).filter(
                Category.name == cat_data.name,
                Category.is_active == "true"
            ).first()
            
            if existing:
                errors.append(f"Category '{cat_data.name}' already exists")
                continue
            
            # Validate parent if provided
            if cat_data.parent_category_id:
                parent = db.query(Category).filter(
                    Category.category_id == cat_data.parent_category_id
                ).first()
                if not parent:
                    errors.append(f"Parent category not found for '{cat_data.name}'")
                    continue
            
            category = Category(
                category_id=uuid4(),
                name=cat_data.name,
                description=cat_data.description,
                parent_category_id=cat_data.parent_category_id,
                icon=cat_data.icon,
                auto_assign_group_id=cat_data.auto_assign_group_id,
                is_active="true"
            )
            
            db.add(category)
            created_categories.append(category)
            
        except Exception as e:
            errors.append(f"Error creating '{cat_data.name}': {str(e)}")
    
    db.commit()
    
    logger.info(f"Bulk created {len(created_categories)} categories by {current_user['email']}")
    if errors:
        logger.warning(f"Bulk creation errors: {errors}")
    
    return [
        CategoryResponse(
            category_id=str(cat.category_id),
            name=cat.name,
            description=cat.description,
            parent_category_id=str(cat.parent_category_id) if cat.parent_category_id else None,
            icon=cat.icon,
            auto_assign_group_id=str(cat.auto_assign_group_id) if cat.auto_assign_group_id else None,
            is_active=True,
            ticket_count=0
        )
        for cat in created_categories
    ]

@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: str,
    category_update: CategoryUpdate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Update category (ADMIN ONLY)
    """
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if new name conflicts
    if category_update.name and category_update.name != category.name:
        existing = db.query(Category).filter(
            Category.name == category_update.name,
            Category.category_id != category_id,
            Category.is_active == "true"
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category '{category_update.name}' already exists"
            )
    
    # Validate parent category
    if category_update.parent_category_id:
        if category_update.parent_category_id == str(category.category_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category cannot be its own parent"
            )
        
        parent = db.query(Category).filter(
            Category.category_id == category_update.parent_category_id
        ).first()
        
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent category not found"
            )
    
    # Update fields
    update_data = category_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "is_active":
            value = "true" if value else "false"
        setattr(category, field, value)
    
    db.commit()
    db.refresh(category)
    
    logger.info(f"Category updated: {category.name} by {current_user['email']}")
    
    ticket_count = db.query(Ticket).filter(Ticket.category_id == category_id).count()
    
    return CategoryResponse(
        category_id=str(category.category_id),
        name=category.name,
        description=category.description,
        parent_category_id=str(category.parent_category_id) if category.parent_category_id else None,
        icon=category.icon,
        auto_assign_group_id=str(category.auto_assign_group_id) if category.auto_assign_group_id else None,
        is_active=category.is_active == "true",
        ticket_count=ticket_count
    )

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: str,
    force: bool = Query(False, description="Permanently delete if true, otherwise soft delete"),
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Delete/Deactivate category (ADMIN ONLY)
    
    - Default: Soft delete (deactivate)
    - ?force=true: Permanently delete (only if no tickets)
    """
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if category has tickets
    ticket_count = db.query(Ticket).filter(
        Ticket.category_id == category_id
    ).count()
    
    if ticket_count > 0 and force:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete category. {ticket_count} tickets are using this category. Use soft delete instead."
        )
    
    # Check if category has subcategories
    subcategory_count = db.query(Category).filter(
        Category.parent_category_id == category_id,
        Category.is_active == "true"
    ).count()
    
    if subcategory_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete category. It has {subcategory_count} active subcategories. Deactivate or delete them first."
        )
    
    if force and ticket_count == 0:
        # Permanently delete
        db.delete(category)
        logger.info(f"Category permanently deleted: {category.name} by {current_user['email']}")
    else:
        # Soft delete (deactivate)
        category.is_active = "false"
        logger.info(f"Category deactivated: {category.name} by {current_user['email']}")
    
    db.commit()
    return None

@router.delete("/bulk", response_model=BulkDeleteResponse)
async def bulk_delete_categories(
    category_ids: List[str],
    force: bool = Query(False, description="Permanently delete if true"),
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Bulk delete/deactivate categories (ADMIN ONLY)
    
    Example: DELETE /api/categories/bulk?force=false
    Body: ["cat-id-1", "cat-id-2", "cat-id-3"]
    """
    deleted_count = 0
    failed = []
    
    for category_id in category_ids:
        try:
            category = db.query(Category).filter(
                Category.category_id == category_id
            ).first()
            
            if not category:
                failed.append({"category_id": category_id, "reason": "Not found"})
                continue
            
            # Check tickets
            ticket_count = db.query(Ticket).filter(
                Ticket.category_id == category_id
            ).count()
            
            if ticket_count > 0 and force:
                failed.append({
                    "category_id": category_id,
                    "name": category.name,
                    "reason": f"{ticket_count} tickets using this category"
                })
                continue
            
            # Check subcategories
            subcategory_count = db.query(Category).filter(
                Category.parent_category_id == category_id,
                Category.is_active == "true"
            ).count()
            
            if subcategory_count > 0:
                failed.append({
                    "category_id": category_id,
                    "name": category.name,
                    "reason": f"Has {subcategory_count} active subcategories"
                })
                continue
            
            if force and ticket_count == 0:
                db.delete(category)
            else:
                category.is_active = "false"
            
            deleted_count += 1
            
        except Exception as e:
            failed.append({
                "category_id": category_id,
                "reason": str(e)
            })
    
    db.commit()
    
    logger.info(f"Bulk deleted {deleted_count} categories by {current_user['email']}")
    
    return BulkDeleteResponse(
        deleted_count=deleted_count,
        failed=failed,
        message=f"Successfully deleted/deactivated {deleted_count} categories"
    )

@router.post("/{category_id}/activate", response_model=CategoryResponse)
async def activate_category(
    category_id: str,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Activate a deactivated category (ADMIN ONLY)
    """
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    category.is_active = "true"
    db.commit()
    db.refresh(category)
    
    logger.info(f"Category activated: {category.name} by {current_user['email']}")
    
    ticket_count = db.query(Ticket).filter(Ticket.category_id == category_id).count()
    
    return CategoryResponse(
        category_id=str(category.category_id),
        name=category.name,
        description=category.description,
        parent_category_id=str(category.parent_category_id) if category.parent_category_id else None,
        icon=category.icon,
        auto_assign_group_id=str(category.auto_assign_group_id) if category.auto_assign_group_id else None,
        is_active=True,
        ticket_count=ticket_count
    )

@router.get("/stats/summary")
async def get_category_stats(
    current_user: dict = Depends(require_role(["admin", "manager"])),
    db: Session = Depends(get_db)
):
    """
    Get category statistics (ADMIN/MANAGER only)
    """
    total_categories = db.query(Category).count()
    active_categories = db.query(Category).filter(Category.is_active == "true").count()
    parent_categories = db.query(Category).filter(
        Category.parent_category_id == None,
        Category.is_active == "true"
    ).count()
    
    # Categories with most tickets
    from sqlalchemy import func
    top_categories = db.query(
        Category.name,
        func.count(Ticket.ticket_id).label('ticket_count')
    ).join(Ticket).group_by(Category.category_id).order_by(
        func.count(Ticket.ticket_id).desc()
    ).limit(5).all()
    
    return {
        "total_categories": total_categories,
        "active_categories": active_categories,
        "inactive_categories": total_categories - active_categories,
        "parent_categories": parent_categories,
        "subcategories": active_categories - parent_categories,
        "top_categories": [
            {"name": name, "ticket_count": count}
            for name, count in top_categories
        ]
    }