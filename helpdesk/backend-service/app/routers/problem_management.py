from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime
from database import get_db
from models.problem_management import Problem, ProblemTicket, ProblemStatus, ProblemPriority
from schemas.problem_management import  ProblemCreate, ProblemUpdate, ProblemResponse
from utils.security import get_current_user, require_role

router = APIRouter(prefix="/api/problems", tags=["Problem Management"])

def generate_problem_number(db: Session) -> str:
    """Generate unique problem number"""
    year = datetime.now().year
    prefix = f"PRB-{year}-"
    
    last_problem = db.query(Problem).filter(
        Problem.problem_number.like(f"{prefix}%")
    ).order_by(desc(Problem.created_at)).first()
    
    next_number = 1
    if last_problem:
        last_number = int(last_problem.problem_number.split('-')[2])
        next_number = last_number + 1
    
    return f"{prefix}{str(next_number).zfill(5)}"

@router.post("", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
async def create_problem(
    problem_data: ProblemCreate,
    current_user: dict = Depends(require_role(["admin", "manager", "technician"])),
    db: Session = Depends(get_db)
):
    """Create a new problem record"""
    problem_number = generate_problem_number(db)
    
    problem = Problem(
        problem_number=problem_number,
        title=problem_data.title,
        description=problem_data.description,
        priority=problem_data.priority,
        category_id=problem_data.category_id,
        created_by=current_user['sub']
    )
    
    db.add(problem)
    db.commit()
    db.refresh(problem)
    
    return ProblemResponse(
        problem_id=str(problem.problem_id),
        problem_number=problem.problem_number,
        title=problem.title,
        description=problem.description,
        status=problem.status.value,
        priority=problem.priority.value,
        category_id=str(problem.category_id) if problem.category_id else None,
        root_cause=problem.root_cause,
        workaround=problem.workaround,
        permanent_solution=problem.permanent_solution,
        assigned_to=str(problem.assigned_to) if problem.assigned_to else None,
        created_by=str(problem.created_by),
        created_at=problem.created_at.isoformat() if problem.created_at else None,
        resolved_at=problem.resolved_at.isoformat() if problem.resolved_at else None
    )

@router.get("", response_model=List[ProblemResponse])
async def get_problems(
    status: Optional[ProblemStatus] = None,
    priority: Optional[ProblemPriority] = None,
    assigned_to_me: bool = False,
    skip: int = 0,
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of problems"""
    query = db.query(Problem)
    
    if assigned_to_me:
        query = query.filter(Problem.assigned_to == current_user['sub'])
    
    if status:
        query = query.filter(Problem.status == status)
    
    if priority:
        query = query.filter(Problem.priority == priority)
    
    problems = query.order_by(desc(Problem.created_at)).offset(skip).limit(limit).all()
    
    return [
        ProblemResponse(
            problem_id=str(p.problem_id),
            problem_number=p.problem_number,
            title=p.title,
            description=p.description,
            status=p.status.value,
            priority=p.priority.value,
            category_id=str(p.category_id) if p.category_id else None,
            root_cause=p.root_cause,
            workaround=p.workaround,
            permanent_solution=p.permanent_solution,
            assigned_to=str(p.assigned_to) if p.assigned_to else None,
            created_by=str(p.created_by),
            created_at=p.created_at.isoformat() if p.created_at else None,
            resolved_at=p.resolved_at.isoformat() if p.resolved_at else None
        )
        for p in problems
    ]

@router.get("/{problem_id}", response_model=ProblemResponse)
async def get_problem(
    problem_id: str,
    db: Session = Depends(get_db)
):
    """Get problem by ID"""
    problem = db.query(Problem).filter(Problem.problem_id == problem_id).first()
    
    if not problem:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Problem not found"
        )
    
    return ProblemResponse(
        problem_id=str(problem.problem_id),
        problem_number=problem.problem_number,
        title=problem.title,
        description=problem.description,
        status=problem.status.value,
        priority=problem.priority.value,
        category_id=str(problem.category_id) if problem.category_id else None,
        root_cause=problem.root_cause,
        workaround=problem.workaround,
        permanent_solution=problem.permanent_solution,
        assigned_to=str(problem.assigned_to) if problem.assigned_to else None,
        created_by=str(problem.created_by),
        created_at=problem.created_at.isoformat() if problem.created_at else None,
        resolved_at=problem.resolved_at.isoformat() if problem.resolved_at else None
    )

@router.patch("/{problem_id}", response_model=ProblemResponse)
async def update_problem(
    problem_id: str,
    problem_update: ProblemUpdate,
    current_user: dict = Depends(require_role(["admin", "manager", "technician"])),
    db: Session = Depends(get_db)
):
    """Update problem record"""
    problem = db.query(Problem).filter(Problem.problem_id == problem_id).first()
    
    if not problem:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Problem not found"
        )
    
    update_data = problem_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(problem, field, value)
    
    if problem_update.status == ProblemStatus.RESOLVED and not problem.resolved_at:
        problem.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(problem)
    
    return ProblemResponse(
        problem_id=str(problem.problem_id),
        problem_number=problem.problem_number,
        title=problem.title,
        description=problem.description,
        status=problem.status.value,
        priority=problem.priority.value,
        category_id=str(problem.category_id) if problem.category_id else None,
        root_cause=problem.root_cause,
        workaround=problem.workaround,
        permanent_solution=problem.permanent_solution,
        assigned_to=str(problem.assigned_to) if problem.assigned_to else None,
        created_by=str(problem.created_by),
        created_at=problem.created_at.isoformat() if problem.created_at else None,
        resolved_at=problem.resolved_at.isoformat() if problem.resolved_at else None
    )

@router.post("/{problem_id}/link-ticket/{ticket_id}")
async def link_ticket_to_problem(
    problem_id: str,
    ticket_id: str,
    current_user: dict = Depends(require_role(["admin", "manager", "technician"])),
    db: Session = Depends(get_db)
):
    """Link a ticket to a problem"""
    existing = db.query(ProblemTicket).filter(
        ProblemTicket.problem_id == problem_id,
        ProblemTicket.ticket_id == ticket_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket already linked to this problem"
        )
    
    link = ProblemTicket(problem_id=problem_id, ticket_id=ticket_id)
    db.add(link)
    db.commit()
    
    return {"success": True, "message": "Ticket linked to problem"}
