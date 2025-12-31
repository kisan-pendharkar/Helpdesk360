from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta
from database import get_db
from models.change_management import (
    ChangeRequest, CABMember, CABReview,
    ChangeType, ChangeStatus, ChangePriority, RiskLevel
)
from schemas.change_management import (
    ChangeRequestCreate, ChangeRequestUpdate, ChangeRequestResponse,
    CABReviewCreate
)
from utils.security import get_current_user, require_role
from services.notification_service import NotificationService

router = APIRouter(prefix="/api/changes", tags=["Change Management"])
notification_service = NotificationService()

def generate_change_number(db: Session) -> str:
    """Generate unique change number"""
    year = datetime.now().year
    prefix = f"CHG-{year}-"
    
    last_change = db.query(ChangeRequest).filter(
        ChangeRequest.change_number.like(f"{prefix}%")
    ).order_by(desc(ChangeRequest.created_at)).first()
    
    next_number = 1
    if last_change:
        last_number = int(last_change.change_number.split('-')[2])
        next_number = last_number + 1
    
    return f"{prefix}{str(next_number).zfill(5)}"

def get_next_cab_meeting_date() -> datetime:
    """Get next CAB meeting date (every Tuesday at 10 AM)"""
    now = datetime.now()
    days_until_tuesday = (2 - now.weekday() + 7) % 7
    if days_until_tuesday == 0:
        days_until_tuesday = 7
    
    next_tuesday = now + timedelta(days=days_until_tuesday)
    next_tuesday = next_tuesday.replace(hour=10, minute=0, second=0, microsecond=0)
    return next_tuesday

@router.post("", response_model=ChangeRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_change_request(
    change_data: ChangeRequestCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new change request"""
    change_number = generate_change_number(db)
    
    cab_review_required = change_data.change_type != ChangeType.STANDARD
    
    change_request = ChangeRequest(
        change_number=change_number,
        title=change_data.title,
        description=change_data.description,
        change_type=change_data.change_type,
        priority=change_data.priority,
        risk_level=change_data.risk_level,
        impact_assessment=change_data.impact_assessment,
        rollback_plan=change_data.rollback_plan,
        implementation_plan=change_data.implementation_plan,
        category_id=change_data.category_id,
        scheduled_start=change_data.scheduled_start,
        scheduled_end=change_data.scheduled_end,
        requester_id=current_user['sub'],
        status=ChangeStatus.DRAFT,
        cab_review_required=cab_review_required
    )
    
    db.add(change_request)
    db.commit()
    db.refresh(change_request)
    
    return ChangeRequestResponse(
        change_id=str(change_request.change_id),
        change_number=change_request.change_number,
        title=change_request.title,
        description=change_request.description,
        change_type=change_request.change_type.value,
        status=change_request.status.value,
        priority=change_request.priority.value,
        risk_level=change_request.risk_level.value,
        requester_id=str(change_request.requester_id),
        scheduled_start=change_request.scheduled_start.isoformat() if change_request.scheduled_start else None,
        scheduled_end=change_request.scheduled_end.isoformat() if change_request.scheduled_end else None,
        cab_review_required=change_request.cab_review_required,
        cab_review_date=change_request.cab_review_date.isoformat() if change_request.cab_review_date else None,
        cab_decision=change_request.cab_decision,
        created_at=change_request.created_at.isoformat() if change_request.created_at else None
    )

@router.post("/{change_id}/submit")
async def submit_for_review(
    change_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit change request for review"""
    change = db.query(ChangeRequest).filter(ChangeRequest.change_id == change_id).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change request not found"
        )
    
    if str(change.requester_id) != current_user['sub']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    if change.change_type == ChangeType.STANDARD:
        change.status = ChangeStatus.APPROVED
        change.cab_decision = "approved"
    elif change.change_type == ChangeType.EMERGENCY:
        change.status = ChangeStatus.REVIEW
        # Notify all CAB members
        cab_members = db.query(CABMember).filter(CABMember.is_active == True).all()
        for member in cab_members:
            await notification_service.send_notification(
                db,
                str(member.user_id),
                "change_emergency_review",
                f"Emergency Change Review Required: {change.change_number}",
                f"Emergency change '{change.title}' requires immediate review",
                "change",
                str(change.change_id)
            )
    else:
        change.status = ChangeStatus.REVIEW
        change.cab_review_date = get_next_cab_meeting_date()
        
        # Notify CAB members
        cab_members = db.query(CABMember).filter(CABMember.is_active == True).all()
        for member in cab_members:
            await notification_service.send_notification(
                db,
                str(member.user_id),
                "change_cab_review",
                f"CAB Review: {change.change_number}",
                f"Change '{change.title}' scheduled for CAB review on {change.cab_review_date.strftime('%Y-%m-%d')}",
                "change",
                str(change.change_id)
            )
    
    db.commit()
    db.refresh(change)
    
    return ChangeRequestResponse(
        change_id=str(change.change_id),
        change_number=change.change_number,
        title=change.title,
        description=change.description,
        change_type=change.change_type.value,
        status=change.status.value,
        priority=change.priority.value,
        risk_level=change.risk_level.value,
        requester_id=str(change.requester_id),
        scheduled_start=change.scheduled_start.isoformat() if change.scheduled_start else None,
        scheduled_end=change.scheduled_end.isoformat() if change.scheduled_end else None,
        cab_review_required=change.cab_review_required,
        cab_review_date=change.cab_review_date.isoformat() if change.cab_review_date else None,
        cab_decision=change.cab_decision,
        created_at=change.created_at.isoformat() if change.created_at else None
    )

@router.get("", response_model=List[ChangeRequestResponse])
async def get_change_requests(
    status: Optional[ChangeStatus] = None,
    change_type: Optional[ChangeType] = None,
    my_requests: bool = False,
    skip: int = 0,
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of change requests"""
    query = db.query(ChangeRequest)
    
    if my_requests:
        query = query.filter(ChangeRequest.requester_id == current_user['sub'])
    
    if status:
        query = query.filter(ChangeRequest.status == status)
    
    if change_type:
        query = query.filter(ChangeRequest.change_type == change_type)
    
    changes = query.order_by(desc(ChangeRequest.created_at)).offset(skip).limit(limit).all()
    
    return [
        ChangeRequestResponse(
            change_id=str(c.change_id),
            change_number=c.change_number,
            title=c.title,
            description=c.description,
            change_type=c.change_type.value,
            status=c.status.value,
            priority=c.priority.value,
            risk_level=c.risk_level.value,
            requester_id=str(c.requester_id),
            scheduled_start=c.scheduled_start.isoformat() if c.scheduled_start else None,
            scheduled_end=c.scheduled_end.isoformat() if c.scheduled_end else None,
            cab_review_required=c.cab_review_required,
            cab_review_date=c.cab_review_date.isoformat() if c.cab_review_date else None,
            cab_decision=c.cab_decision,
            created_at=c.created_at.isoformat() if c.created_at else None
        )
        for c in changes
    ]

@router.get("/{change_id}", response_model=ChangeRequestResponse)
async def get_change_request(
    change_id: str,
    db: Session = Depends(get_db)
):
    """Get change request by ID"""
    change = db.query(ChangeRequest).filter(ChangeRequest.change_id == change_id).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change request not found"
        )
    
    return ChangeRequestResponse(
        change_id=str(change.change_id),
        change_number=change.change_number,
        title=change.title,
        description=change.description,
        change_type=change.change_type.value,
        status=change.status.value,
        priority=change.priority.value,
        risk_level=change.risk_level.value,
        requester_id=str(change.requester_id),
        scheduled_start=change.scheduled_start.isoformat() if change.scheduled_start else None,
        scheduled_end=change.scheduled_end.isoformat() if change.scheduled_end else None,
        cab_review_required=change.cab_review_required,
        cab_review_date=change.cab_review_date.isoformat() if change.cab_review_date else None,
        cab_decision=change.cab_decision,
        created_at=change.created_at.isoformat() if change.created_at else None
    )

@router.post("/{change_id}/cab-review")
async def submit_cab_review(
    change_id: str,
    review_data: CABReviewCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit CAB review for a change request"""
    cab_member = db.query(CABMember).filter(
        CABMember.user_id == current_user['sub'],
        CABMember.is_active == True
    ).first()
    
    if not cab_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only CAB members can submit reviews"
        )
    
    existing_review = db.query(CABReview).filter(
        CABReview.change_id == change_id,
        CABReview.reviewer_id == current_user['sub']
    ).first()
    
    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already submitted review for this change"
        )
    
    review = CABReview(
        change_id=change_id,
        reviewer_id=current_user['sub'],
        decision=review_data.decision,
        comments=review_data.comments
    )
    
    db.add(review)
    db.commit()
    
    # Check if all CAB members have reviewed
    change = db.query(ChangeRequest).filter(ChangeRequest.change_id == change_id).first()
    total_cab_members = db.query(CABMember).filter(CABMember.is_active == True).count()
    review_count = db.query(CABReview).filter(CABReview.change_id == change_id).count()
    
    if review_count >= total_cab_members:
        reviews = db.query(CABReview).filter(CABReview.change_id == change_id).all()
        approved = sum(1 for r in reviews if r.decision == "approved")
        rejected = sum(1 for r in reviews if r.decision == "rejected")
        
        if rejected > 0:
            final_decision = "rejected"
            change.status = ChangeStatus.REJECTED
        elif approved >= total_cab_members * 0.5:
            final_decision = "approved"
            change.status = ChangeStatus.APPROVED
        else:
            final_decision = "deferred"
        
        change.cab_decision = final_decision
        db.commit()
        
        # Notify requester
        await notification_service.send_notification(
            db,
            str(change.requester_id),
            f"change_{final_decision}",
            f"Change {final_decision.title()}: {change.change_number}",
            f"Your change request '{change.title}' has been {final_decision}",
            "change",
            str(change.change_id)
        )
    
    return {"success": True, "message": "Review submitted"}
