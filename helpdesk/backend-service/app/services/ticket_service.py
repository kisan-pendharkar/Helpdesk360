from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from datetime import datetime, timedelta
from typing import Optional, Dict
import json

from models.ticket import (
    Ticket, AssignmentRule, SLAPolicy, TechnicianGroup, GroupMember,
    TicketPriority
)

class TicketService:
    
    @staticmethod
    async def generate_ticket_number(db: Session) -> str:
        """Generate unique ticket number"""
        year = datetime.now().year
        prefix = f"INC-{year}-"
        
        last_ticket = db.query(Ticket).filter(
            Ticket.ticket_number.like(f"{prefix}%")
        ).order_by(desc(Ticket.created_at)).first()
        
        next_number = 1
        if last_ticket:
            last_number = int(last_ticket.ticket_number.split('-')[2])
            next_number = last_number + 1
        
        return f"{prefix}{str(next_number).zfill(5)}"
    
    @staticmethod
    async def calculate_sla(priority: TicketPriority, db: Session) -> Optional[datetime]:
        """Calculate SLA due date based on priority"""
        sla_policy = db.query(SLAPolicy).filter(
            SLAPolicy.priority == priority,
            SLAPolicy.is_active == "true"
        ).first()
        
        if not sla_policy:
            return None
        
        return datetime.utcnow() + timedelta(minutes=sla_policy.resolution_time_minutes)
    
    @staticmethod
    async def auto_assign(ticket_data: dict, db: Session) -> Dict[str, Optional[str]]:
        """Auto-assign ticket based on rules"""
        rules = db.query(AssignmentRule).filter(
            AssignmentRule.is_active == "true"
        ).order_by(AssignmentRule.priority).all()
        
        for rule in rules:
            try:
                conditions = json.loads(rule.conditions)
            except:
                continue
            
            if TicketService.matches_rule(ticket_data, conditions):
                if rule.assign_to_type == "user":
                    return {
                        "assigned_to": str(rule.assign_to_id),
                        "assigned_group_id": None
                    }
                elif rule.assign_to_type == "group":
                    # Get least busy technician from group
                    technician = await TicketService.get_least_busy_technician(
                        rule.assign_to_id, db
                    )
                    return {
                        "assigned_to": str(technician.user_id) if technician else None,
                        "assigned_group_id": str(rule.assign_to_id)
                    }
        
        return {"assigned_to": None, "assigned_group_id": None}
    
    @staticmethod
    def matches_rule(ticket_data: dict, conditions: dict) -> bool:
        """Check if ticket matches rule conditions"""
        if 'category_id' in conditions:
            if str(ticket_data.get('category_id')) != conditions['category_id']:
                return False
        
        if 'priority' in conditions:
            if ticket_data.get('priority') != conditions['priority']:
                return False
        
        if 'keywords' in conditions:
            text = f"{ticket_data.get('title', '')} {ticket_data.get('description', '')}".lower()
            if not any(kw.lower() in text for kw in conditions['keywords']):
                return False
        
        return True
    
    @staticmethod
    async def get_least_busy_technician(group_id: str, db: Session):
        """Get technician with least open tickets from group"""
        members = db.query(GroupMember).filter(
            GroupMember.group_id == group_id
        ).all()
        
        if not members:
            return None
        
        # Count open tickets for each member
        member_ids = [str(m.user_id) for m in members]
        
        ticket_counts = db.query(
            Ticket.assigned_to,
            func.count(Ticket.ticket_id).label('count')
        ).filter(
            Ticket.assigned_to.in_(member_ids),
            Ticket.status.in_(['open', 'assigned', 'in_progress'])
        ).group_by(Ticket.assigned_to).all()
        
        # Create a dictionary of counts
        count_dict = {str(t[0]): t[1] for t in ticket_counts}
        
        # Find member with least tickets
        least_busy = min(members, key=lambda m: count_dict.get(str(m.user_id), 0))
        
        return least_busy
