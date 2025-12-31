from pydantic import BaseModel
from typing import Optional

class ProblemCreate(BaseModel):
    title: str
    description: str
    priority: str = "medium"
    category_id: Optional[str] = None

class ProblemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    root_cause: Optional[str] = None
    workaround: Optional[str] = None
    permanent_solution: Optional[str] = None
    assigned_to: Optional[str] = None

class ProblemResponse(BaseModel):
    problem_id: str
    problem_number: str
    title: str
    description: Optional[str]
    status: str
    priority: str
    category_id: Optional[str]
    root_cause: Optional[str]
    workaround: Optional[str]
    permanent_solution: Optional[str]
    assigned_to: Optional[str]
    created_by: str
    created_at: Optional[str]
    resolved_at: Optional[str]
