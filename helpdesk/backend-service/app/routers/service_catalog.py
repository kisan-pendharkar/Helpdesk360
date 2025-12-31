from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json
from database import get_db
from models.service_catalog import ServiceCatalogItem, ServiceRequest, Approval,    ItemCategory, RequestStatus
from schemas.service_catalog import  CatalogItemResponse, ServiceRequestCreate,  ServiceRequestResponse, ApprovalDecision
from utils.security import get_current_user
from services.notification_service import NotificationService

router = APIRouter(prefix="/api/catalog", tags=["Service Catalog"])
notification_service = NotificationService()

@router.get("/items", response_model=List[CatalogItemResponse])
async def get_catalog_items(
    category: Optional[ItemCategory] = None,
    db: Session = Depends(get_db)
):
    """Get all catalog items"""
    query = db.query(ServiceCatalogItem).filter(ServiceCatalogItem.is_active == "true")
    
    if category:
        query = query.filter(ServiceCatalogItem.category == category)
    
    items = query.all()
    
    return [
        CatalogItemResponse(
            item_id=str(item.item_id),
            name=item.name,
            description=item.description,
            category=item.category.value,
            icon_url=item.icon_url,
            requires_approval=item.requires_approval == "true",
            estimated_delivery_days=item.estimated_delivery_days,
            cost=float(item.cost) if item.cost else None
        )
        for item in items
    ]

@router.post("/requests", response_model=ServiceRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_service_request(
    request_data: ServiceRequestCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new service request"""
    # Get catalog item
    item = db.query(ServiceCatalogItem).filter(
        ServiceCatalogItem.item_id == request_data.item_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catalog item not found"
        )
    
    # Generate request number
    year = datetime.now().year
    count = db.query(ServiceRequest).count()
    request_number = f"SR-{year}-{str(count + 1).zfill(5)}"
    
    # Create request
    service_request = ServiceRequest(
        request_number=request_number,
        item_id=request_data.item_id,
        requester_id=current_user['sub'],
        status=RequestStatus.PENDING_APPROVAL if item.requires_approval == "true" else RequestStatus.APPROVED,
        priority=request_data.priority,
        justification=request_data.justification,
        quantity=request_data.quantity,
        custom_fields=json.dumps(request_data.custom_fields) if request_data.custom_fields else None
    )
    
    db.add(service_request)
    db.commit()
    db.refresh(service_request)
    
    # If requires approval, create approval record
    if item.requires_approval == "true":
        # TODO: Get manager from user's department
        approval = Approval(
            request_id=service_request.request_id,
            approver_id=current_user['sub'],  # Placeholder
            approval_level=1,
            status="pending"
        )
        db.add(approval)
        db.commit()
    
    return ServiceRequestResponse(
        request_id=str(service_request.request_id),
        request_number=service_request.request_number,
        item_id=str(service_request.item_id),
        requester_id=str(service_request.requester_id),
        status=service_request.status.value,
        priority=service_request.priority,
        justification=service_request.justification,
        quantity=service_request.quantity,
        created_at=service_request.created_at
    )

@router.get("/requests/my", response_model=List[ServiceRequestResponse])
async def get_my_requests(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's service requests"""
    requests = db.query(ServiceRequest).filter(
        ServiceRequest.requester_id == current_user['sub']
    ).order_by(ServiceRequest.created_at.desc()).all()
    
    return [
        ServiceRequestResponse(
            request_id=str(req.request_id),
            request_number=req.request_number,
            item_id=str(req.item_id),
            requester_id=str(req.requester_id),
            status=req.status.value,
            priority=req.priority,
            justification=req.justification,
            quantity=req.quantity,
            created_at=req.created_at
        )
        for req in requests
    ]

@router.post("/approvals/{approval_id}/respond")
async def respond_to_approval(
    approval_id: str,
    decision: ApprovalDecision,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Approve or reject a service request"""
    approval = db.query(Approval).filter(Approval.approval_id == approval_id).first()
    
    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval not found"
        )
    
    if str(approval.approver_id) != current_user['sub']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    # Update approval
    approval.status = decision.decision
    approval.comments = decision.comments
    approval.responded_at = datetime.utcnow()
    
    # Update service request
    service_request = db.query(ServiceRequest).filter(
        ServiceRequest.request_id == approval.request_id
    ).first()
    
    if decision.decision == "approved":
        service_request.status = RequestStatus.APPROVED
    else:
        service_request.status = RequestStatus.REJECTED
    
    db.commit()
    
    # Send notification to requester
    await notification_service.send_notification(
        db,
        str(service_request.requester_id),
        f"request_{decision.decision}",
        f"Service Request {decision.decision.title()}",
        f"Your service request {service_request.request_number} has been {decision.decision}",
        "service_request",
        str(service_request.request_id)
    )
    
    return {"success": True, "message": f"Request {decision.decision}"}
