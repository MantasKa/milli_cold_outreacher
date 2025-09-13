"""Tests for ICP Builder functionality."""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from src.core.icp_service import ICPService
from src.data.models import ICPProfile, User, Lead


class TestICPService:
    """Test cases for ICP service."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.icp_service = ICPService()
        self.mock_user_id = 1
        self.sample_icp_data = {
            'name': 'SaaS Startups',
            'industry': 'Technology',
            'company_size_min': 10,
            'company_size_max': 100,
            'locations': ['United States', 'Canada'],
            'job_titles': ['CEO', 'CTO', 'VP of Sales'],
            'pain_points': ['Lead Generation', 'Customer Acquisition'],
            'budget_range': '5k-10k',
            'technology_stack': ['Salesforce', 'HubSpot']
        }
    
    def test_validate_icp_data_valid(self):
        """Test ICP data validation with valid data."""
        is_valid, errors = self.icp_service.validate_icp_data(self.sample_icp_data)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_icp_data_missing_name(self):
        """Test ICP data validation with missing name."""
        invalid_data = self.sample_icp_data.copy()
        del invalid_data['name']
        
        is_valid, errors = self.icp_service.validate_icp_data(invalid_data)
        assert is_valid is False
        assert "Profile name is required" in errors
    
    def test_validate_icp_data_missing_industry(self):
        """Test ICP data validation with missing industry."""
        invalid_data = self.sample_icp_data.copy()
        del invalid_data['industry']
        
        is_valid, errors = self.icp_service.validate_icp_data(invalid_data)
        assert is_valid is False
        assert "Industry is required" in errors
    
    def test_validate_icp_data_invalid_company_size(self):
        """Test ICP data validation with invalid company size range."""
        invalid_data = self.sample_icp_data.copy()
        invalid_data['company_size_min'] = 100
        invalid_data['company_size_max'] = 50
        
        is_valid, errors = self.icp_service.validate_icp_data(invalid_data)
        assert is_valid is False
        assert "Minimum company size cannot be greater than maximum" in errors
    
    def test_validate_icp_data_no_job_titles(self):
        """Test ICP data validation with no job titles."""
        invalid_data = self.sample_icp_data.copy()
        invalid_data['job_titles'] = []
        
        is_valid, errors = self.icp_service.validate_icp_data(invalid_data)
        assert is_valid is False
        assert "At least one job title is required" in errors
    
    def test_validate_icp_data_no_pain_points(self):
        """Test ICP data validation with no pain points."""
        invalid_data = self.sample_icp_data.copy()
        invalid_data['pain_points'] = []
        
        is_valid, errors = self.icp_service.validate_icp_data(invalid_data)
        assert is_valid is False
        assert "At least one pain point is required" in errors
    
    @patch('src.core.icp_service.db_manager')
    def test_calculate_lead_icp_score_perfect_match(self, mock_db_manager):
        """Test ICP score calculation with perfect match."""
        # Create mock ICP profile
        icp_profile = Mock(spec=ICPProfile)
        icp_profile.industry = 'Technology'
        icp_profile.company_size_min = 10
        icp_profile.company_size_max = 100
        icp_profile.job_titles = ['CEO', 'CTO']
        icp_profile.locations = ['United States']
        icp_profile.technology_stack = ['Salesforce']
        
        # Create mock lead
        lead = Mock(spec=Lead)
        lead.industry = 'Technology'
        lead.company_size = 50
        lead.job_title = 'CEO'
        lead.location = 'United States'
        lead.additional_data = {'technology_stack': ['Salesforce', 'HubSpot']}
        
        score = self.icp_service.calculate_lead_icp_score(lead, icp_profile)
        
        # Should be very high score (close to 100%)
        assert score > 90
    
    @patch('src.core.icp_service.db_manager')
    def test_calculate_lead_icp_score_no_match(self, mock_db_manager):
        """Test ICP score calculation with no match."""
        # Create mock ICP profile
        icp_profile = Mock(spec=ICPProfile)
        icp_profile.industry = 'Technology'
        icp_profile.company_size_min = 10
        icp_profile.company_size_max = 100
        icp_profile.job_titles = ['CEO', 'CTO']
        icp_profile.locations = ['United States']
        icp_profile.technology_stack = ['Salesforce']
        
        # Create mock lead with no matching data
        lead = Mock(spec=Lead)
        lead.industry = 'Healthcare'
        lead.company_size = 1000
        lead.job_title = 'Doctor'
        lead.location = 'Canada'
        lead.additional_data = {'technology_stack': ['Epic', 'Cerner']}
        
        score = self.icp_service.calculate_lead_icp_score(lead, icp_profile)
        
        # Should be low score
        assert score < 30
    
    def test_parse_company_size_strings(self):
        """Test parsing of company size strings."""
        # Test various company size formats
        assert self.icp_service._parse_company_size("10-50") == 10
        assert self.icp_service._parse_company_size("100+") == 100
        assert self.icp_service._parse_company_size("500") == 500
        assert self.icp_service._parse_company_size("") is None
        assert self.icp_service._parse_company_size("invalid") is None


if __name__ == "__main__":
    pytest.main([__file__])
