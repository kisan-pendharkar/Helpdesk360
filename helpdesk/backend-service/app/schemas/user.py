from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List, Dict
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: str = "end_user"
    department_id: Optional[str] = None
    phone: Optional[str] = None
    
    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
    
    @validator('department_id', pre=True)
    def validate_uuid(cls, v):
        if v == '' or v is None:
            return None
        return v

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[str] = None
    department_id: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None
    password: Optional[str] = None
    
    @validator('password')
    def password_strength(cls, v):
        if v and len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
    
    @validator('department_id', pre=True)
    def validate_uuid(cls, v):
        if v == '' or v is None:
            return None
        return v

class UserResponse(BaseModel):
    user_id: str
    email: str
    first_name: str
    last_name: str
    role: str
    status: str
    phone: Optional[str]
    department_id: Optional[str]
    avatar_url: Optional[str]
    created_at: Optional[str]
    last_login: Optional[str]

class UserDetailResponse(UserResponse):
    ticket_stats: Optional[Dict] = None

class PasswordReset(BaseModel):
    new_password: str
    
    @validator('new_password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v

class BulkUserCreate(BaseModel):
    users: List[UserCreate]

class UserStatsResponse(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    suspended_users: int
    users_by_role: Dict[str, int]