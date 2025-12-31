from pydantic import BaseModel, validator
from typing import Optional, List

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    parent_category_id: Optional[str] = None
    icon: Optional[str] = None
    auto_assign_group_id: Optional[str] = None
    
    @validator('name')
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Category name cannot be empty')
        if len(v) > 100:
            raise ValueError('Category name cannot exceed 100 characters')
        return v.strip()
    
    @validator('parent_category_id', 'auto_assign_group_id', pre=True)
    def validate_uuid_fields(cls, v):
        if v == '' or v is None:
            return None
        return v

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_category_id: Optional[str] = None
    icon: Optional[str] = None
    auto_assign_group_id: Optional[str] = None
    is_active: Optional[bool] = None
    
    @validator('name')
    def name_not_empty(cls, v):
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Category name cannot be empty')
            if len(v) > 100:
                raise ValueError('Category name cannot exceed 100 characters')
            return v.strip()
        return v
    
    @validator('parent_category_id', 'auto_assign_group_id', pre=True)
    def validate_uuid_fields(cls, v):
        if v == '' or v is None:
            return None
        return v

class CategoryResponse(BaseModel):
    category_id: str
    name: str
    description: Optional[str]
    parent_category_id: Optional[str]
    icon: Optional[str]
    auto_assign_group_id: Optional[str]
    is_active: bool
    ticket_count: int = 0

class CategoryTreeResponse(BaseModel):
    category_id: str
    name: str
    description: Optional[str]
    icon: Optional[str]
    parent_category_id: Optional[str]
    is_active: bool
    ticket_count: int = 0
    children: List['CategoryTreeResponse'] = []

CategoryTreeResponse.update_forward_refs()

class BulkCategoryCreate(BaseModel):
    categories: List[CategoryCreate]

class BulkDeleteResponse(BaseModel):
    deleted_count: int
    failed: List[dict]
    message: str