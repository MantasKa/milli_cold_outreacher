"""Input validation utilities for the AI Outreach Engine."""

import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from loguru import logger


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class EmailValidator:
    """Email validation utilities."""
    
    @staticmethod
    def validate_format(email: str) -> bool:
        """Validate email format using regex."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_domain(email: str, allowed_domains: List[str] = None) -> bool:
        """Validate email domain against allowed list."""
        if not allowed_domains:
            return True
        
        domain = email.split('@')[1].lower() if '@' in email else ''
        return domain in [d.lower() for d in allowed_domains]
    
    @staticmethod
    def is_disposable_email(email: str) -> bool:
        """Check if email is from a disposable email service."""
        disposable_domains = [
            '10minutemail.com', 'tempmail.org', 'guerrillamail.com',
            'mailinator.com', 'throwaway.email', 'temp-mail.org'
        ]
        
        domain = email.split('@')[1].lower() if '@' in email else ''
        return domain in disposable_domains


class PhoneValidator:
    """Phone number validation utilities."""
    
    @staticmethod
    def validate_format(phone: str) -> bool:
        """Validate phone number format."""
        # Remove all non-digit characters
        digits_only = re.sub(r'\D', '', phone)
        # Check if it's a valid length (7-15 digits)
        return 7 <= len(digits_only) <= 15
    
    @staticmethod
    def clean_phone(phone: str) -> str:
        """Clean phone number to digits only."""
        return re.sub(r'\D', '', phone)
    
    @staticmethod
    def format_phone(phone: str, country_code: str = "+1") -> str:
        """Format phone number with country code."""
        cleaned = PhoneValidator.clean_phone(phone)
        if cleaned:
            return f"{country_code}{cleaned}"
        return phone


class CompanyValidator:
    """Company information validation utilities."""
    
    @staticmethod
    def validate_company_name(name: str) -> bool:
        """Validate company name format."""
        if not name or len(name.strip()) < 2:
            return False
        
        # Check for valid characters (letters, numbers, spaces, common punctuation)
        pattern = r'^[a-zA-Z0-9\s\.,&\-\'()]+$'
        return bool(re.match(pattern, name.strip()))
    
    @staticmethod
    def validate_domain(domain: str) -> bool:
        """Validate company domain format."""
        pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        return bool(re.match(pattern, domain))
    
    @staticmethod
    def extract_domain_from_email(email: str) -> Optional[str]:
        """Extract domain from email address."""
        if '@' in email:
            return email.split('@')[1].lower()
        return None


class LeadValidator:
    """Lead data validation utilities."""
    
    @staticmethod
    def validate_lead_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate complete lead data."""
        errors = []
        
        # Required fields
        required_fields = ['email']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")
        
        # Email validation
        if 'email' in data and data['email']:
            if not EmailValidator.validate_format(data['email']):
                errors.append("Invalid email format")
            elif EmailValidator.is_disposable_email(data['email']):
                errors.append("Disposable email addresses not allowed")
        
        # Phone validation
        if 'phone' in data and data['phone']:
            if not PhoneValidator.validate_format(data['phone']):
                errors.append("Invalid phone number format")
        
        # Company name validation
        if 'company_name' in data and data['company_name']:
            if not CompanyValidator.validate_company_name(data['company_name']):
                errors.append("Invalid company name format")
        
        # Job title validation
        if 'job_title' in data and data['job_title']:
            if len(data['job_title'].strip()) < 2:
                errors.append("Job title too short")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_bulk_import_data(data: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Validate bulk import data and separate valid/invalid records."""
        valid_records = []
        invalid_records = []
        
        for i, record in enumerate(data):
            is_valid, errors = LeadValidator.validate_lead_data(record)
            
            if is_valid:
                valid_records.append(record)
            else:
                invalid_records.append({
                    'row': i + 1,
                    'data': record,
                    'errors': errors
                })
        
        return valid_records, invalid_records


class ICPValidator:
    """ICP profile validation utilities."""
    
    @staticmethod
    def validate_icp_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate ICP profile data."""
        errors = []
        
        # Required fields
        if 'name' not in data or not data['name']:
            errors.append("ICP profile name is required")
        
        # Company size validation
        if 'company_size_min' in data and 'company_size_max' in data:
            min_size = data['company_size_min']
            max_size = data['company_size_max']
            
            if min_size is not None and max_size is not None:
                if min_size > max_size:
                    errors.append("Minimum company size cannot be greater than maximum")
                if min_size < 1 or max_size < 1:
                    errors.append("Company size must be positive")
        
        # Industry validation
        if 'industry' in data and data['industry']:
            if len(data['industry'].strip()) < 2:
                errors.append("Industry name too short")
        
        # Location validation
        if 'locations' in data and data['locations']:
            if not isinstance(data['locations'], list):
                errors.append("Locations must be a list")
            elif len(data['locations']) == 0:
                errors.append("At least one location must be specified")
        
        # Job titles validation
        if 'job_titles' in data and data['job_titles']:
            if not isinstance(data['job_titles'], list):
                errors.append("Job titles must be a list")
            elif len(data['job_titles']) == 0:
                errors.append("At least one job title must be specified")
        
        return len(errors) == 0, errors


class CampaignValidator:
    """Campaign validation utilities."""
    
    @staticmethod
    def validate_campaign_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate campaign data."""
        errors = []
        
        # Required fields
        if 'name' not in data or not data['name']:
            errors.append("Campaign name is required")
        
        # Email template validation
        if 'email_template' in data and data['email_template']:
            if len(data['email_template'].strip()) < 10:
                errors.append("Email template too short")
        
        # Subject line validation
        if 'subject_line' in data and data['subject_line']:
            if len(data['subject_line'].strip()) < 5:
                errors.append("Subject line too short")
            elif len(data['subject_line'].strip()) > 100:
                errors.append("Subject line too long")
        
        # Daily send limit validation
        if 'max_daily_sends' in data and data['max_daily_sends']:
            if not isinstance(data['max_daily_sends'], int) or data['max_daily_sends'] < 1:
                errors.append("Daily send limit must be a positive integer")
            elif data['max_daily_sends'] > 1000:
                errors.append("Daily send limit too high (max 1000)")
        
        return len(errors) == 0, errors


class DataSanitizer:
    """Data sanitization utilities."""
    
    @staticmethod
    def sanitize_string(text: str, max_length: int = None) -> str:
        """Sanitize string input."""
        if not text:
            return ""
        
        # Remove potentially harmful characters
        text = re.sub(r'[<>"\']', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Truncate if max_length specified
        if max_length and len(text) > max_length:
            text = text[:max_length-3] + "..."
        
        return text
    
    @staticmethod
    def sanitize_email(email: str) -> str:
        """Sanitize email address."""
        if not email:
            return ""
        
        # Convert to lowercase and strip whitespace
        email = email.lower().strip()
        
        # Remove any whitespace
        email = re.sub(r'\s', '', email)
        
        return email
    
    @staticmethod
    def sanitize_phone(phone: str) -> str:
        """Sanitize phone number."""
        if not phone:
            return ""
        
        # Remove all non-digit characters
        return re.sub(r'\D', '', phone)
    
    @staticmethod
    def sanitize_lead_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize complete lead data."""
        sanitized = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                if key == 'email':
                    sanitized[key] = DataSanitizer.sanitize_email(value)
                elif key == 'phone':
                    sanitized[key] = DataSanitizer.sanitize_phone(value)
                else:
                    sanitized[key] = DataSanitizer.sanitize_string(value)
            else:
                sanitized[key] = value
        
        return sanitized


def validate_api_key(api_key: str, service: str) -> bool:
    """Validate API key format for different services."""
    if not api_key or len(api_key.strip()) < 10:
        return False
    
    # Service-specific validation
    if service.lower() == 'openai':
        return api_key.startswith('sk-')
    elif service.lower() == 'apollo':
        return len(api_key) >= 20
    elif service.lower() == 'clearbit':
        return len(api_key) >= 20
    
    # Generic validation
    return len(api_key) >= 10


def validate_url(url: str) -> bool:
    """Validate URL format."""
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_timezone(timezone: str) -> bool:
    """Validate timezone string."""
    try:
        from datetime import datetime
        import pytz
        pytz.timezone(timezone)
        return True
    except:
        return False
