from pydantic import BaseModel
from typing import Optional

class NotificationResponse(BaseModel):
    notification_id: str
    user_id: str
    type: str
    title: str
    message: str
    entity_type: Optional[str]
    entity_id: Optional[str]
    is_read: bool
    created_at: str
