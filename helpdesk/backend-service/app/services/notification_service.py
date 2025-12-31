from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from models.notification import Notification
from routers.notifications import notification_manager

class NotificationService:
    
    @staticmethod
    async def send_notification(       db: Session,
        user_id: str,
        notification_type: str,
        title: str,
        message: str,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None
    ):
        """Send notification to user"""
        # Save to database
        notification = Notification(
            user_id=user_id,
            type=notification_type,
            title=title,
            message=message,
            entity_type=entity_type,
            entity_id=entity_id
        )
        
        db.add(notification)
        db.commit()
        db.refresh(notification)
        
        # Send via WebSocket
        await notification_manager.send_notification(
            user_id,
            notification.to_dict()
        )
        
        return notification
    
    @staticmethod
    async def notify_ticket_assigned(db: Session, ticket):
        """Notify when ticket is assigned"""
        if ticket.assigned_to:
            await NotificationService.send_notification(
                db,
                str(ticket.assigned_to),
                "ticket_assigned",
                f"New Ticket Assigned: {ticket.ticket_number}",
                f"Ticket '{ticket.title}' has been assigned to you",
                "ticket",
                str(ticket.ticket_id)
            )
    
    @staticmethod
    async def notify_ticket_updated(db: Session, ticket, updated_by: str):
        """Notify when ticket is updated"""
        # Notify requester
        if str(ticket.requester_id) != updated_by:
            await NotificationService.send_notification(
                db,
                str(ticket.requester_id),
                "ticket_updated",
                f"Ticket Updated: {ticket.ticket_number}",
                f"Your ticket '{ticket.title}' has been updated",
                "ticket",
                str(ticket.ticket_id)
            )
    
    @staticmethod
    async def notify_comment_added(db: Session, ticket, comment_user_id: str):
        """Notify when comment is added"""
        # Notify assigned technician if not the commenter
        if ticket.assigned_to and str(ticket.assigned_to) != comment_user_id:
            await NotificationService.send_notification(
                db,
                str(ticket.assigned_to),
                "ticket_comment",
                f"New Comment on {ticket.ticket_number}",
                f"New comment added to ticket '{ticket.title}'",
                "ticket",
                str(ticket.ticket_id)
            )
        
        # Notify requester if not the commenter
        if str(ticket.requester_id) != comment_user_id:
            await NotificationService.send_notification(
                db,
                str(ticket.requester_id),
                "ticket_comment",
                f"New Comment on {ticket.ticket_number}",
                f"New comment added to your ticket '{ticket.title}'",
                "ticket",
                str(ticket.ticket_id)
            )
