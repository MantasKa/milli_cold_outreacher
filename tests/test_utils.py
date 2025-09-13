"""Tests for utility functions."""

import pytest
from datetime import datetime
from src.utils.helpers import (
    generate_secure_token,
    hash_password,
    validate_email,
    validate_phone,
    calculate_lead_score,
    format_company_size,
    calculate_response_rate,
    calculate_booking_rate,
    sanitize_text,
    truncate_text
)
from src.utils.validators import (
    EmailValidator,
    PhoneValidator,
    CompanyValidator,
    LeadValidator,
    ICPValidator,
    CampaignValidator
)


class TestHelpers:
    """Test helper functions."""
    
    def test_generate_secure_token(self):
        """Test secure token generation."""
        token = generate_secure_token(32)
        assert len(token) == 43  # Base64 encoded 32 bytes
        assert isinstance(token, str)
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "test_password"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) == 64  # SHA-256 hex digest
        assert hashed == hash_password(password)  # Deterministic
    
    def test_validate_email(self):
        """Test email validation."""
        assert validate_email("test@example.com") == True
        assert validate_email("user.name+tag@domain.co.uk") == True
        assert validate_email("invalid-email") == False
        assert validate_email("@domain.com") == False
        assert validate_email("test@") == False
    
    def test_validate_phone(self):
        """Test phone validation."""
        assert validate_phone("+1-555-123-4567") == True
        assert validate_phone("5551234567") == True
        assert validate_phone("(555) 123-4567") == True
        assert validate_phone("123") == False  # Too short
        assert validate_phone("12345678901234567890") == False  # Too long
    
    def test_calculate_lead_score(self):
        """Test lead score calculation."""
        score = calculate_lead_score(80.0, 70.0, 60.0)
        assert score == 71.0  # (80*0.4 + 70*0.3 + 60*0.3)
        
        score = calculate_lead_score(100.0, 100.0, 100.0)
        assert score == 100.0
        
        score = calculate_lead_score(0.0, 0.0, 0.0)
        assert score == 0.0
    
    def test_format_company_size(self):
        """Test company size formatting."""
        assert format_company_size(5) == "1-9 employees"
        assert format_company_size(25) == "10-49 employees"
        assert format_company_size(100) == "50-199 employees"
        assert format_company_size(300) == "200-499 employees"
        assert format_company_size(750) == "500-999 employees"
        assert format_company_size(2500) == "1,000-4,999 employees"
        assert format_company_size(10000) == "5,000+ employees"
    
    def test_calculate_response_rate(self):
        """Test response rate calculation."""
        assert calculate_response_rate(10, 100) == 10.0
        assert calculate_response_rate(0, 100) == 0.0
        assert calculate_response_rate(50, 0) == 0.0
        assert calculate_response_rate(25, 200) == 12.5
    
    def test_calculate_booking_rate(self):
        """Test booking rate calculation."""
        assert calculate_booking_rate(5, 20) == 25.0
        assert calculate_booking_rate(0, 20) == 0.0
        assert calculate_booking_rate(10, 0) == 0.0
        assert calculate_booking_rate(3, 15) == 20.0
    
    def test_sanitize_text(self):
        """Test text sanitization."""
        assert sanitize_text("  Hello   World  ") == "Hello World"
        assert sanitize_text("<script>alert('xss')</script>") == "scriptalert('xss')/script"
        assert sanitize_text("") == ""
        assert sanitize_text(None) == ""
    
    def test_truncate_text(self):
        """Test text truncation."""
        assert truncate_text("Short text", 20) == "Short text"
        assert truncate_text("This is a very long text that should be truncated", 20) == "This is a very lo..."
        assert truncate_text("", 10) == ""


class TestValidators:
    """Test validation functions."""
    
    def test_email_validator(self):
        """Test email validation."""
        assert EmailValidator.validate_format("test@example.com") == True
        assert EmailValidator.validate_format("invalid-email") == False
        assert EmailValidator.is_disposable_email("test@10minutemail.com") == True
        assert EmailValidator.is_disposable_email("test@example.com") == False
    
    def test_phone_validator(self):
        """Test phone validation."""
        assert PhoneValidator.validate_format("+1-555-123-4567") == True
        assert PhoneValidator.validate_format("123") == False
        assert PhoneValidator.clean_phone("+1-555-123-4567") == "15551234567"
    
    def test_company_validator(self):
        """Test company validation."""
        assert CompanyValidator.validate_company_name("Acme Corp") == True
        assert CompanyValidator.validate_company_name("A") == False
        assert CompanyValidator.validate_domain("example.com") == True
        assert CompanyValidator.validate_domain("invalid..domain") == False
    
    def test_lead_validator(self):
        """Test lead data validation."""
        valid_data = {
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "company_name": "Acme Corp"
        }
        is_valid, errors = LeadValidator.validate_lead_data(valid_data)
        assert is_valid == True
        assert len(errors) == 0
        
        invalid_data = {
            "email": "invalid-email",
            "first_name": "",
            "company_name": "A"
        }
        is_valid, errors = LeadValidator.validate_lead_data(invalid_data)
        assert is_valid == False
        assert len(errors) > 0
    
    def test_icp_validator(self):
        """Test ICP data validation."""
        valid_icp = {
            "name": "Tech Startups",
            "industry": "Technology",
            "company_size_min": 10,
            "company_size_max": 100,
            "locations": ["US", "Canada"],
            "job_titles": ["CEO", "CTO"]
        }
        is_valid, errors = ICPValidator.validate_icp_data(valid_icp)
        assert is_valid == True
        assert len(errors) == 0
        
        invalid_icp = {
            "name": "",
            "company_size_min": 100,
            "company_size_max": 50
        }
        is_valid, errors = ICPValidator.validate_icp_data(invalid_icp)
        assert is_valid == False
        assert len(errors) > 0
    
    def test_campaign_validator(self):
        """Test campaign data validation."""
        valid_campaign = {
            "name": "Q1 Outreach",
            "email_template": "Hello {first_name}, I hope this email finds you well...",
            "subject_line": "Quick question about {company_name}",
            "max_daily_sends": 50
        }
        is_valid, errors = CampaignValidator.validate_campaign_data(valid_campaign)
        assert is_valid == True
        assert len(errors) == 0
        
        invalid_campaign = {
            "name": "",
            "email_template": "Hi",
            "subject_line": "Test",
            "max_daily_sends": 2000
        }
        is_valid, errors = CampaignValidator.validate_campaign_data(invalid_campaign)
        assert is_valid == False
        assert len(errors) > 0


if __name__ == "__main__":
    pytest.main([__file__])
