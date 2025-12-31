from typing import Optional

def sanitize_uuid_field(value: Optional[str]) -> Optional[str]:
    """
    Sanitize UUID field by converting empty strings to None
    """
    if value == '' or value is None:
        return None
    return value

def sanitize_uuid_fields(data: dict, fields: list) -> dict:
    """
    Sanitize multiple UUID fields in a dictionary
    
    Args:
        data: Dictionary containing the fields
        fields: List of field names to sanitize
    
    Returns:
        Dictionary with sanitized fields
    """
    sanitized = data.copy()
    for field in fields:
        if field in sanitized:
            sanitized[field] = sanitize_uuid_field(sanitized[field])
    return sanitized
