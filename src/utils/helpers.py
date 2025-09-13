"""Helper utility functions for the AI Outreach Engine."""

import re
import hashlib
import secrets
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger


def generate_secure_token(length: int = 32) -> str:
    """Generate a secure random token."""
    return secrets.token_urlsafe(length)


def hash_password(password: str) -> str:
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email: str) -> bool:
    """Validate email address format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate phone number format."""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    # Check if it's a valid length (7-15 digits)
    return 7 <= len(digits_only) <= 15


def clean_phone(phone: str) -> str:
    """Clean and format phone number."""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    return digits_only


def extract_domain(email: str) -> Optional[str]:
    """Extract domain from email address."""
    if '@' in email:
        return email.split('@')[1].lower()
    return None


def calculate_lead_score(icp_score: float, engagement_score: float, 
                        response_score: float = 0.0) -> float:
    """Calculate overall lead score based on multiple factors."""
    # Weighted average of different scores
    weights = {
        'icp': 0.4,
        'engagement': 0.3,
        'response': 0.3
    }
    
    total_score = (
        icp_score * weights['icp'] +
        engagement_score * weights['engagement'] +
        response_score * weights['response']
    )
    
    return min(100.0, max(0.0, total_score))


def format_company_size(size: int) -> str:
    """Format company size into readable string."""
    if size < 10:
        return "1-9 employees"
    elif size < 50:
        return "10-49 employees"
    elif size < 200:
        return "50-199 employees"
    elif size < 500:
        return "200-499 employees"
    elif size < 1000:
        return "500-999 employees"
    elif size < 5000:
        return "1,000-4,999 employees"
    else:
        return "5,000+ employees"


def calculate_response_rate(responses: int, total_sent: int) -> float:
    """Calculate response rate percentage."""
    if total_sent == 0:
        return 0.0
    return round((responses / total_sent) * 100, 2)


def calculate_booking_rate(meetings: int, responses: int) -> float:
    """Calculate meeting booking rate percentage."""
    if responses == 0:
        return 0.0
    return round((meetings / responses) * 100, 2)


def get_optimal_send_time(timezone: str = "UTC") -> datetime:
    """Get optimal send time based on timezone (simplified logic)."""
    now = datetime.now()
    
    # Simple logic: send between 9 AM and 5 PM on weekdays
    # In a real implementation, this would be more sophisticated
    if now.weekday() < 5:  # Monday to Friday
        if 9 <= now.hour < 17:
            return now
        else:
            # Set to next business day at 9 AM
            next_day = now + timedelta(days=1)
            while next_day.weekday() > 4:  # Skip weekends
                next_day += timedelta(days=1)
            return next_day.replace(hour=9, minute=0, second=0, microsecond=0)
    else:
        # Weekend - set to next Monday at 9 AM
        days_until_monday = 7 - now.weekday()
        next_monday = now + timedelta(days=days_until_monday)
        return next_monday.replace(hour=9, minute=0, second=0, microsecond=0)


def sanitize_text(text: str) -> str:
    """Sanitize text for safe storage and display."""
    if not text:
        return ""
    
    # Remove potentially harmful characters
    text = re.sub(r'[<>"\']', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def parse_csv_headers(headers: List[str]) -> Dict[str, str]:
    """Parse and standardize CSV headers."""
    header_mapping = {
        'first_name': ['first_name', 'firstname', 'first name', 'fname'],
        'last_name': ['last_name', 'lastname', 'last name', 'lname'],
        'email': ['email', 'email_address', 'email address'],
        'phone': ['phone', 'phone_number', 'phone number', 'telephone'],
        'company_name': ['company', 'company_name', 'company name', 'organization'],
        'job_title': ['title', 'job_title', 'job title', 'position'],
        'linkedin_url': ['linkedin', 'linkedin_url', 'linkedin url', 'linkedin profile'],
        'location': ['location', 'city', 'address', 'country']
    }
    
    standardized_headers = {}
    
    for header in headers:
        header_lower = header.lower().strip()
        for standard_key, variations in header_mapping.items():
            if header_lower in variations:
                standardized_headers[standard_key] = header
                break
    
    return standardized_headers


def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> List[str]:
    """Validate that required fields are present and not empty."""
    missing_fields = []
    
    for field in required_fields:
        if field not in data or not data[field] or str(data[field]).strip() == "":
            missing_fields.append(field)
    
    return missing_fields


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency amount."""
    if currency == "USD":
        return f"${amount:,.2f}"
    elif currency == "EUR":
        return f"€{amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"


def get_time_ago(dt: datetime) -> str:
    """Get human-readable time ago string."""
    now = datetime.now()
    diff = now - dt
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        return "Just now"


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split a list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two dictionaries, with dict2 taking precedence."""
    merged = dict1.copy()
    merged.update(dict2)
    return merged


def safe_get(data: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get a value from a dictionary with nested key support."""
    keys = key.split('.')
    current = data
    
    for k in keys:
        if isinstance(current, dict) and k in current:
            current = current[k]
        else:
            return default
    
    return current


def log_performance(func_name: str, start_time: datetime, end_time: datetime = None) -> None:
    """Log function performance metrics."""
    if end_time is None:
        end_time = datetime.now()
    
    duration = (end_time - start_time).total_seconds()
    logger.info(f"Function {func_name} completed in {duration:.2f} seconds")
