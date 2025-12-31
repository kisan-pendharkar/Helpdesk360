from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional
from datetime import datetime, timedelta

from database import get_db
from models.ticket import Ticket, TicketStatus
from utils.security import get_current_user, require_role

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/dashboard")
async def get_dashboard_metrics(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive dashboard metrics"""
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).isoformat()
    if not end_date:
        end_date = datetime.utcnow().isoformat()
    
    # Total tickets
    total_tickets = db.query(Ticket).filter(
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    # Open tickets
    open_tickets = db.query(Ticket).filter(
        Ticket.status.in_([TicketStatus.OPEN, TicketStatus.ASSIGNED, TicketStatus.IN_PROGRESS]),
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    # Resolved tickets
    resolved_tickets = db.query(Ticket).filter(
        Ticket.status == TicketStatus.RESOLVED,
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    # Closed tickets
    closed_tickets = db.query(Ticket).filter(
        Ticket.status == TicketStatus.CLOSED,
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    # Status distribution
    status_dist = db.query(
        Ticket.status,
        func.count(Ticket.ticket_id).label('count')
    ).filter(
        Ticket.created_at.between(start_date, end_date)
    ).group_by(Ticket.status).all()
    
    # Priority distribution
    priority_dist = db.query(
        Ticket.priority,
        func.count(Ticket.ticket_id).label('count')
    ).filter(
        Ticket.created_at.between(start_date, end_date)
    ).group_by(Ticket.priority).all()
    
    return {
        "ticket_metrics": {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "resolved_tickets": resolved_tickets,
            "closed_tickets": closed_tickets
        },
        "status_distribution": [
            {"status": status.value, "count": count}
            for status, count in status_dist
        ],
        "priority_distribution": [
            {"priority": priority.value, "count": count}
            for priority, count in priority_dist
        ]
    }

@router.get("/reports/summary")
async def get_summary_report(
    start_date: str = Query(...),
    end_date: str = Query(...),
    current_user: dict = Depends(require_role(["admin", "manager"])),
    db: Session = Depends(get_db)
):
    """Get comprehensive summary report"""
    
    total_tickets = db.query(Ticket).filter(
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    # By Status
    by_status = db.query(
        Ticket.status,
        func.count(Ticket.ticket_id)
    ).filter(
        Ticket.created_at.between(start_date, end_date)
    ).group_by(Ticket.status).all()
    
    # By Priority
    by_priority = db.query(
        Ticket.priority,
        func.count(Ticket.ticket_id)
    ).filter(
        Ticket.created_at.between(start_date, end_date)
    ).group_by(Ticket.priority).all()
    
    # SLA metrics
    total_resolved = db.query(Ticket).filter(
        Ticket.resolved_at.isnot(None),
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    within_sla = db.query(Ticket).filter(
        Ticket.resolved_at.isnot(None),
        Ticket.resolved_at <= Ticket.sla_due_date,
        Ticket.created_at.between(start_date, end_date)
    ).count()
    
    report = {
        "period": {
            "start": start_date,
            "end": end_date
        },
        "tickets": {
            "total": total_tickets,
            "by_status": {status.value: count for status, count in by_status},
            "by_priority": {priority.value: count for priority, count in by_priority}
        },
        "sla": {
            "total_resolved": total_resolved,
            "within_sla": within_sla,
            "breached_sla": total_resolved - within_sla,
            "compliance_rate": (within_sla / total_resolved * 100) if total_resolved > 0 else 0
        }
    }
    
    return report
