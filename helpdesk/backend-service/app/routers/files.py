from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import mimetypes
from datetime import datetime

from database import get_db
from utils.security import get_current_user
from config import settings

router = APIRouter(prefix="/api/files", tags=["Files"])

# File metadata storage (could be a database table)
file_metadata = {}

ALLOWED_EXTENSIONS = {
    'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx',
    'txt', 'csv', 'jpg', 'jpeg', 'png', 'gif', 'zip'
}

def validate_file(filename: str, file_size: int):
    """Validate file extension and size"""
    extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum limit of {settings.MAX_FILE_SIZE / (1024*1024)}MB"
        )

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Upload a file"""
    try:
        # Create upload directory if not exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Validate file
        validate_file(file.filename, file_size)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        extension = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        stored_filename = f"{file_id}.{extension}" if extension else file_id
        file_path = os.path.join(settings.UPLOAD_DIR, stored_filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Get MIME type
        mime_type = mimetypes.guess_type(file.filename)[0] or 'application/octet-stream'
        
        # Store metadata
        metadata = {
            "file_id": file_id,
            "original_filename": file.filename,
            "stored_filename": stored_filename,
            "file_path": file_path,
            "file_size": file_size,
            "mime_type": mime_type,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "uploaded_by": current_user['sub'],
            "uploaded_at": datetime.utcnow().isoformat()
        }
        
        file_metadata[file_id] = metadata
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "size": file_size,
            "mime_type": mime_type
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/{file_id}")
async def download_file(
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Download a file"""
    metadata = file_metadata.get(file_id)
    
    if not metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    if not os.path.exists(metadata['file_path']):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    return FileResponse(
        path=metadata['file_path'],
        filename=metadata['original_filename'],
        media_type=metadata['mime_type']
    )

@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file"""
    metadata = file_metadata.get(file_id)
    
    if not metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Check permissions
    if metadata['uploaded_by'] != current_user['sub'] and current_user['role'] not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized to delete this file")
    
    # Delete file from disk
    try:
        if os.path.exists(metadata['file_path']):
            os.remove(metadata['file_path'])
    except Exception as e:
        pass
    
    # Delete metadata
    del file_metadata[file_id]
    
    return {"success": True, "message": "File deleted successfully"}
