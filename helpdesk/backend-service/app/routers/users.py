from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
from datetime import datetime
import logging

from app.database import get_db
from app.models.user import User, Department, UserRole, UserStatus
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserDetailResponse,
    PasswordReset, BulkUserCreate, UserStatsResponse
)
from app.utils.security import (
    get_current_user, require_role, get_password_hash, verify_password
)

router = APIRouter(prefix="/api/users", tags=["User Management"])
logger = logging.getLogger(__name__)

# ============================================================================
# USER CRUD OPERATIONS (ADMIN ONLY)
# ============================================================================

@router.get("", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    role: Optional[UserRole] = None,
    status: Optional[UserStatus] = None,
    search: Optional[str] = None,
    department_id: Optional[str] = None,
    current_user: dict = Depends(require_role(["admin", "manager"])),
    db: Session = Depends(get_db)
):
    """
    Get list of users with filters (Admin/Manager only)
    """
    query = db.query(User)
    
    # Apply filters
    if role:
        query = query.filter(User.role == role)
    
    if status:
        query = query.filter(User.status == status)
    
    if department_id:
        query = query.filter(User.department_id == department_id)
    
    if search:
        query = query.filter(
            or_(
                User.email.ilike(f"%{search}%"),
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%")
            )
        )
    
    # Manager can only see their department
    if current_user['role'] == 'manager':
        manager = db.query(User).filter(User.user_id == current_user['sub']).first()
        if manager and manager.department_id:
            query = query.filter(User.department_id == manager.department_id)
    
    users = query.offset(skip).limit(limit).all()
    
    return [UserResponse(**user.to_dict()) for user in users]

@router.get("/stats", response_model=UserStatsResponse)
async def get_user_stats(
    current_user: dict = Depends(require_role(["admin", "manager"])),
    db: Session = Depends(get_db)
):
    """
    Get user statistics (Admin/Manager only)
    """
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.status == UserStatus.ACTIVE).count()
    inactive_users = db.query(User).filter(User.status == UserStatus.INACTIVE).count()
    suspended_users = db.query(User).filter(User.status == UserStatus.SUSPENDED).count()
    
    # Users by role
    role_distribution = db.query(
        User.role,
        func.count(User.user_id).label('count')
    ).group_by(User.role).all()
    
    return UserStatsResponse(
        total_users=total_users,
        active_users=active_users,
        inactive_users=inactive_users,
        suspended_users=suspended_users,
        users_by_role={role.value: count for role, count in role_distribution}
    )

@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: str,
    current_user: dict = Depends(require_role(["admin", "manager"])),
    db: Session = Depends(get_db)
):
    """
    Get user by ID (Admin/Manager only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get ticket statistics
    from app.models.ticket import Ticket
    ticket_stats = {
        "total_tickets": db.query(Ticket).filter(Ticket.requester_id == user_id).count(),
        "open_tickets": db.query(Ticket).filter(
            Ticket.requester_id == user_id,
            Ticket.status.in_(['open', 'assigned', 'in_progress'])
        ).count(),
        "resolved_tickets": db.query(Ticket).filter(
            Ticket.requester_id == user_id,
            Ticket.status == 'resolved'
        ).count()
    }
    
    user_dict = user.to_dict()
    user_dict['ticket_stats'] = ticket_stats
    
    return UserDetailResponse(**user_dict)

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Create a new user (Admin only)
    """
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        role=user_data.role,
        department_id=user_data.department_id,
        phone=user_data.phone,
        status=UserStatus.ACTIVE
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    logger.info(f"User created: {new_user.email} by {current_user['email']}")
    
    return UserResponse(**new_user.to_dict())

@router.post("/bulk", response_model=List[UserResponse])
async def create_users_bulk(
    bulk_data: BulkUserCreate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Create multiple users at once (Admin only)
    """
    created_users = []
    errors = []
    
    for user_data in bulk_data.users:
        try:
            # Check if exists
            existing = db.query(User).filter(User.email == user_data.email).first()
            if existing:
                errors.append(f"User {user_data.email} already exists")
                continue
            
            hashed_password = get_password_hash(user_data.password)
            new_user = User(
                email=user_data.email,
                password_hash=hashed_password,
                first_name=user_data.first_name,
                last_name=user_data.last_name,
                role=user_data.role,
                department_id=user_data.department_id,
                phone=user_data.phone,
                status=UserStatus.ACTIVE
            )
            
            db.add(new_user)
            created_users.append(new_user)
            
        except Exception as e:
            errors.append(f"Error creating {user_data.email}: {str(e)}")
    
    db.commit()
    
    logger.info(f"Bulk created {len(created_users)} users by {current_user['email']}")
    if errors:
        logger.warning(f"Bulk creation errors: {errors}")
    
    return [UserResponse(**user.to_dict()) for user in created_users]

@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_update: UserUpdate,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Update user (Admin only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check email uniqueness
    if user_update.email and user_update.email != user.email:
        existing = db.query(User).filter(
            User.email == user_update.email,
            User.user_id != user_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )
    
    # Update fields
    update_data = user_update.dict(exclude_unset=True, exclude={'password'})
    for field, value in update_data.items():
        setattr(user, field, value)
    
    # Update password if provided
    if user_update.password:
        user.password_hash = get_password_hash(user_update.password)
    
    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    logger.info(f"User updated: {user.email} by {current_user['email']}")
    
    return UserResponse(**user.to_dict())

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    force: bool = Query(False, description="Permanently delete if true"),
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Delete/Deactivate user (Admin only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent deleting self
    if str(user.user_id) == current_user['sub']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    # Check if user has tickets
    from app.models.ticket import Ticket
    ticket_count = db.query(Ticket).filter(
        or_(
            Ticket.requester_id == user_id,
            Ticket.assigned_to == user_id
        )
    ).count()
    
    if ticket_count > 0 and force:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete user. {ticket_count} tickets associated. Use deactivate instead."
        )
    
    if force and ticket_count == 0:
        # Permanent delete
        db.delete(user)
        logger.info(f"User permanently deleted: {user.email} by {current_user['email']}")
    else:
        # Deactivate
        user.status = UserStatus.INACTIVE
        logger.info(f"User deactivated: {user.email} by {current_user['email']}")
    
    db.commit()
    return None

@router.post("/{user_id}/activate", response_model=UserResponse)
async def activate_user(
    user_id: str,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Activate a deactivated user (Admin only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.status = UserStatus.ACTIVE
    db.commit()
    db.refresh(user)
    
    logger.info(f"User activated: {user.email} by {current_user['email']}")
    
    return UserResponse(**user.to_dict())

@router.post("/{user_id}/suspend", response_model=UserResponse)
async def suspend_user(
    user_id: str,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Suspend a user (Admin only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if str(user.user_id) == current_user['sub']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot suspend your own account"
        )
    
    user.status = UserStatus.SUSPENDED
    db.commit()
    db.refresh(user)
    
    logger.info(f"User suspended: {user.email} by {current_user['email']}")
    
    return UserResponse(**user.to_dict())

@router.post("/{user_id}/reset-password")
async def admin_reset_password(
    user_id: str,
    password_data: PasswordReset,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Reset user password (Admin only)
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.password_hash = get_password_hash(password_data.new_password)
    db.commit()
    
    logger.info(f"Password reset for: {user.email} by {current_user['email']}")
    
    return {"success": True, "message": "Password reset successfully"}

# ============================================================================
# DEPARTMENT MANAGEMENT
# ============================================================================

@router.get("/departments/list")
async def get_departments(
    db: Session = Depends(get_db)
):
    """
    Get all departments
    """
    departments = db.query(Department).all()
    
    return [
        {
            "department_id": str(dept.department_id),
            "name": dept.name,
            "manager_id": str(dept.manager_id) if dept.manager_id else None,
            "description": dept.description
        }
        for dept in departments
    ]

@router.post("/departments", status_code=status.HTTP_201_CREATED)
async def create_department(
    name: str,
    description: str = None,
    manager_id: str = None,
    current_user: dict = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """
    Create a new department (Admin only)
    """
    department = Department(
        name=name,
        description=description,
        manager_id=manager_id
    )
    
    db.add(department)
    db.commit()
    db.refresh(department)
    
    return {
        "department_id": str(department.department_id),
        "name": department.name,
        "description": department.description,
        "manager_id": str(department.manager_id) if department.manager_id else None
    }