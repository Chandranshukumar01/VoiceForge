"""
Input sanitization and validation.
"""

import re
import bleach
from typing import Dict, Any, List


class InputSanitizer:
    """Sanitize and validate user inputs"""
    
    # Patterns for dangerous input detection
    DANGEROUS_PATTERNS = [
        r'<script[^>]*>.*?</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'data:text/html',
        r'\.\./',
        r'\.\\',
    ]
    
    # Allowed tags for HTML cleaning
    ALLOWED_TAGS = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
    ALLOWED_ATTRIBUTES = {}
    
    @classmethod
    def sanitize_html(cls, html: str) -> str:
        """Clean HTML to remove dangerous tags"""
        return bleach.clean(
            html,
            tags=cls.ALLOWED_TAGS,
            attributes=cls.ALLOWED_ATTRIBUTES,
            strip=True
        )
    
    @classmethod
    def sanitize_text(cls, text: str) -> str:
        """Sanitize plain text input"""
        if not isinstance(text, str):
            return str(text)
        
        # Remove control characters
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', text)
        
        # Limit length
        max_length = 10000
        if len(text) > max_length:
            text = text[:max_length]
        
        return text.strip()
    
    @classmethod
    def detect_dangerous_input(cls, text: str) -> bool:
        """Detect potentially dangerous input patterns"""
        text_lower = text.lower()
        
        for pattern in cls.DANGEROUS_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False
    
    @classmethod
    def sanitize_dict(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively sanitize dictionary values"""
        result = {}
        for key, value in data.items():
            if isinstance(value, str):
                result[key] = cls.sanitize_text(value)
            elif isinstance(value, dict):
                result[key] = cls.sanitize_dict(value)
            elif isinstance(value, list):
                result[key] = cls.sanitize_list(value)
            else:
                result[key] = value
        return result
    
    @classmethod
    def sanitize_list(cls, data: List[Any]) -> List[Any]:
        """Recursively sanitize list items"""
        result = []
        for item in data:
            if isinstance(item, str):
                result.append(cls.sanitize_text(item))
            elif isinstance(item, dict):
                result.append(cls.sanitize_dict(item))
            elif isinstance(item, list):
                result.append(cls.sanitize_list(item))
            else:
                result.append(item)
        return result
    
    @classmethod
    def validate_filename(cls, filename: str) -> str:
        """Validate and sanitize filename"""
        # Remove path components
        filename = filename.replace('..', '').replace('/', '').replace('\\', '')
        
        # Remove null bytes
        filename = filename.replace('\x00', '')
        
        # Limit length
        if len(filename) > 255:
            name, ext = filename[:250].rsplit('.', 1) if '.' in filename else (filename[:250], '')
            filename = f"{name}.{ext}" if ext else name
        
        return filename
