from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, func
from typing import List, Optional
from datetime import datetime, timedelta
import json
from database import get_db
from models.ticket import  Ticket, TicketComment, TicketAttachment, Category, TicketStatus, TicketPriority, AssignmentRule, SLAPolicy
from schemas.ticket import TicketCreate, TicketUpdate, TicketResponse, CommentCreate, CommentResponse, CategoryResponse
from utils.security import get_current_user
from services.ticket_service import TicketService
from services.notification_service import NotificationService
from utils.helpers import sanitize_uuid_fields

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])
ticket_service = TicketService()
notification_service = NotificationService()

@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new ticket"""
    ticket_number = await ticket_service.generate_ticket_number(db)
    
    new_ticket_data = {
        "ticket_number": ticket_number,
        "title": ticket_data.title,
        "description": ticket_data.description,
        "priority": ticket_data.priority,
        "category_id": ticket_data.category_id,
        "urgency": ticket_data.urgency,
        "impact": ticket_data.impact,
        "channel": ticket_data.channel,
        "requester_id": current_user['sub'],
        "status": TicketStatus.OPEN
    }
    
    # Sanitize UUID fields
    new_ticket_data = sanitize_uuid_fields(
        new_ticket_data, 
        ['category_id', 'subcategory_id', 'assigned_to', 'assigned_group_id']
    )

    # --- MISSING CODE ADDED BELOW ---

    # 1. Create the SQLAlchemy model instance
    new_ticket = Ticket(**new_ticket_data)
    
    # 2. Add to database and commit
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    
    # 3. Return the created ticket object so FastAPI can validate it
    return TicketResponse(**new_ticket.to_dict())

@router.get("", response_model=List[TicketResponse])
async def get_tickets(
    status: Optional[TicketStatus] = None,
    priority: Optional[TicketPriority] = None,
    assigned_to_me: bool = False,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of tickets with filters"""
    query = db.query(Ticket)
    
    # Role-based filtering
    if current_user['role'] == 'end_user':
        query = query.filter(Ticket.requester_id == current_user['sub'])
    elif assigned_to_me:
        query = query.filter(Ticket.assigned_to == current_user['sub'])
    
    # Apply filters
    if status:
        query = query.filter(Ticket.status == status)
    
    if priority:
        query = query.filter(Ticket.priority == priority)
    
    if search:
        query = query.filter(
            or_(
                Ticket.title.ilike(f"%{search}%"),
                Ticket.description.ilike(f"%{search}%"),
                Ticket.ticket_number.ilike(f"%{search}%")
            )
        )
    
    # Execute query
    tickets = query.order_by(desc(Ticket.created_at)).offset(skip).limit(limit).all()
    
    return [TicketResponse(**ticket.to_dict()) for ticket in tickets]

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get ticket by ID"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user['role'] == 'end_user' and str(ticket.requester_id) != current_user['sub']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this ticket"
        )
    
    return TicketResponse(**ticket.to_dict())

@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_update: TicketUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user['role'] == 'end_user':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update tickets"
        )
    
    # Store old assigned_to for notification
    old_assigned_to = ticket.assigned_to
    
    # Update fields
    update_data = ticket_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    # Update timestamps based on status
    if ticket_update.status == TicketStatus.RESOLVED and not ticket.resolved_at:
        ticket.resolved_at = datetime.utcnow()
    elif ticket_update.status == TicketStatus.CLOSED and not ticket.closed_at:
        ticket.closed_at = datetime.utcnow()
    
    ticket.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(ticket)
    
    # Send notification if assignment changed
    if ticket_update.assigned_to and str(old_assigned_to) != ticket_update.assigned_to:
        await notification_service.send_notification(
            db,
            ticket_update.assigned_to,
            "ticket_assigned",
            f"Ticket Assigned: {ticket.ticket_number}",
            f"Ticket '{ticket.title}' has been assigned to you",
            "ticket",
            str(ticket.ticket_id)
        )
    
    return TicketResponse(**ticket.to_dict())

@router.post("/{ticket_id}/comments", response_model=CommentResponse)
async def add_comment(
    ticket_id: str,
    comment_data: CommentCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add comment to ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    comment = TicketComment(
        ticket_id=ticket_id,
        user_id=current_user['sub'],
        comment=comment_data.comment,
        is_internal="true" if comment_data.is_internal else "false"
    )
    
    db.add(comment)
    db.commit()
    db.refresh(comment)
    
    # Send notification to assigned technician
    if ticket.assigned_to and str(ticket.assigned_to) != current_user['sub']:
        await notification_service.send_notification(
            db,
            str(ticket.assigned_to),
            "ticket_comment",
            f"New Comment on {ticket.ticket_number}",
            f"New comment added to ticket '{ticket.title}'",
            "ticket",
            str(ticket.ticket_id)
        )
    
    return CommentResponse(
        comment_id=str(comment.comment_id),
        ticket_id=str(comment.ticket_id),
        user_id=str(comment.user_id),
        comment=comment.comment,
        is_internal=comment.is_internal == "true",
        created_at=comment.created_at
    )

@router.get("/{ticket_id}/comments", response_model=List[CommentResponse])
async def get_comments(
    ticket_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all comments for a ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    query = db.query(TicketComment).filter(TicketComment.ticket_id == ticket_id)
    
    # Hide internal comments from end users
    if current_user['role'] == 'end_user':
        query = query.filter(TicketComment.is_internal == "false")
    
    comments = query.order_by(TicketComment.created_at).all()
    
    return [
        CommentResponse(
            comment_id=str(c.comment_id),
            ticket_id=str(c.ticket_id),
            user_id=str(c.user_id),
            comment=c.comment,
            is_internal=c.is_internal == "true",
            created_at=c.created_at
        )
        for c in comments
    ]

@router.get("/categories/list", response_model=List[CategoryResponse])
async def get_categories(db: Session = Depends(get_db)):
    """Get all active categories"""
    categories = db.query(Category).filter(Category.is_active == "true").all()
    
    return [
        CategoryResponse(
            category_id=str(c.category_id),
            name=c.name,
            description=c.description,
            parent_category_id=str(c.parent_category_id) if c.parent_category_id else None,
            icon=c.icon
        )
        for c in categories
    ]
