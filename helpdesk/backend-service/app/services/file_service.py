import os
import shutil
from typing import Optional
import uuid

from config import settings

class FileService:
    
    @staticmethod
    def save_file(file_content: bytes, original_filename: str) -> dict:
        """Save file to disk and return metadata"""
        # Create upload directory if not exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        extension = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
        stored_filename = f"{file_id}.{extension}" if extension else file_id
        file_path = os.path.join(settings.UPLOAD_DIR, stored_filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return {
            "file_id": file_id,
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_path": file_path,
            "file_size": len(file_content)
        }
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete file from disk"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except Exception as e:
            return False
    
    @staticmethod
    def get_file_path(file_id: str, extension: str) -> str:
        """Get file path from file ID"""
        stored_filename = f"{file_id}.{extension}" if extension else file_id
        return os.path.join(settings.UPLOAD_DIR, stored_filename)
