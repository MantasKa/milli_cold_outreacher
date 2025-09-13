"""
Test Lead Validation Agent
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import json

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.lead_validation_agent import LeadValidationAgent
from data.ai_schemas import ICPProfile, LeadSearchParameters

class TestLeadValidationAgent:
    """Test cases for LeadValidationAgent"""
    
    @pytest.fixture
    def agent(self):
        """Create a LeadValidationAgent instance for testing"""
        return LeadValidationAgent()
    
    @pytest.fixture
    def sample_icp_profile(self):
        """Sample ICP profile for testing"""
        return {
            "id": 1,
            "industry": "technology",
            "company_size": "mid-size",
            "location": "San Francisco, CA",
            "decision_makers": ["CTO", "VP Engineering"],
            "pain_points": ["scaling challenges", "technical debt"],
            "technology_stack": ["Python", "AWS", "Docker"],
            "budget_range": "mid-market",
            "revenue_range": "10M-50M",
            "growth_stage": "growth"
        }
    
    @pytest.fixture
    def sample_leads(self):
        """Sample leads for testing"""
        return [
            {
                "company_name": "TechCorp",
                "industry": "technology",
                "company_size": "mid-size",
                "location": "San Francisco, CA",
                "website": "techcorp.com",
                "source": "web"
            },
            {
                "company_name": "RetailCorp",
                "industry": "retail",
                "company_size": "large",
                "location": "New York, NY",
                "website": "retailcorp.com",
                "source": "web"
            },
            {
                "company_name": "StartupCorp",
                "industry": "technology",
                "company_size": "small",
                "location": "Austin, TX",
                "website": "startupcorp.com",
                "source": "social"
            }
        ]
    
    @pytest.mark.asyncio
    async def test_validate_and_score_leads_success(self, agent, sample_icp_profile, sample_leads):
        """Test successful lead validation and scoring"""
        with patch.object(agent, '_call_model') as mock_call_model, \
             patch.object(agent, '_parse_validation_results') as mock_parse, \
             patch.object(agent, '_store_validation_results') as mock_store:
            
            # Mock model response
            mock_response = json.dumps({
                "validations": [
                    {
                        "company_name": "TechCorp",
                        "validation_score": 0.9,
                        "is_validated": True,
                        "validation_reasons": ["Matches industry", "Matches company size", "Matches location"],
                        "confidence": 0.95
                    },
                    {
                        "company_name": "RetailCorp",
                        "validation_score": 0.3,
                        "is_validated": False,
                        "validation_reasons": ["Wrong industry", "Wrong company size"],
                        "confidence": 0.85
                    },
                    {
                        "company_name": "StartupCorp",
                        "validation_score": 0.6,
                        "is_validated": False,
                        "validation_reasons": ["Matches industry", "Wrong company size"],
                        "confidence": 0.75
                    }
                ]
            })
            mock_call_model.return_value = mock_response
            
            mock_parse.return_value = [
                {
                    "company_name": "TechCorp",
                    "validation_score": 0.9,
                    "is_validated": True,
                    "validation_reasons": ["Matches industry", "Matches company size", "Matches location"],
                    "confidence": 0.95
                },
                {
                    "company_name": "RetailCorp",
                    "validation_score": 0.3,
                    "is_validated": False,
                    "validation_reasons": ["Wrong industry", "Wrong company size"],
                    "confidence": 0.85
                },
                {
                    "company_name": "StartupCorp",
                    "validation_score": 0.6,
                    "is_validated": False,
                    "validation_reasons": ["Matches industry", "Wrong company size"],
                    "confidence": 0.75
                }
            ]
            
            # Execute
            result = await agent.validate_and_score_leads(sample_leads, sample_icp_profile)
            
            # Assertions
            assert len(result) == 3
            assert all("validation_score" in lead for lead in result)
            assert all("is_validated" in lead for lead in result)
            assert all("validation_reasons" in lead for lead in result)
            assert all("confidence" in lead for lead in result)
            
            # Check specific results
            tech_corp = next(lead for lead in result if lead["company_name"] == "TechCorp")
            assert tech_corp["validation_score"] == 0.9
            assert tech_corp["is_validated"] is True
            assert tech_corp["confidence"] == 0.95
            
            retail_corp = next(lead for lead in result if lead["company_name"] == "RetailCorp")
            assert retail_corp["validation_score"] == 0.3
            assert retail_corp["is_validated"] is False
            assert retail_corp["confidence"] == 0.85
            
            startup_corp = next(lead for lead in result if lead["company_name"] == "StartupCorp")
            assert startup_corp["validation_score"] == 0.6
            assert startup_corp["is_validated"] is False
            assert startup_corp["confidence"] == 0.75
            
            mock_call_model.assert_called_once()
            mock_parse.assert_called_once()
            mock_store.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_validate_and_score_leads_fallback(self, agent, sample_icp_profile, sample_leads):
        """Test fallback to adaptive scoring when model fails"""
        with patch.object(agent, '_call_model') as mock_call_model, \
             patch.object(agent, '_fallback_validation') as mock_fallback, \
             patch.object(agent, '_store_validation_results') as mock_store:
            
            # Mock model failure
            mock_call_model.side_effect = Exception("Model error")
            mock_fallback.return_value = [
                {
                    "company_name": "TechCorp",
                    "validation_score": 0.8,
                    "is_validated": True,
                    "validation_reasons": ["Fallback validation"],
                    "confidence": 0.7
                },
                {
                    "company_name": "RetailCorp",
                    "validation_score": 0.4,
                    "is_validated": False,
                    "validation_reasons": ["Fallback validation"],
                    "confidence": 0.6
                },
                {
                    "company_name": "StartupCorp",
                    "validation_score": 0.5,
                    "is_validated": False,
                    "validation_reasons": ["Fallback validation"],
                    "confidence": 0.5
                }
            ]
            
            # Execute
            result = await agent.validate_and_score_leads(sample_leads, sample_icp_profile)
            
            # Assertions
            assert len(result) == 3
            assert all("validation_score" in lead for lead in result)
            assert all("is_validated" in lead for lead in result)
            assert all("validation_reasons" in lead for lead in result)
            assert all("confidence" in lead for lead in result)
            
            mock_call_model.assert_called_once()
            mock_fallback.assert_called_once()
            mock_store.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_fallback_validation(self, agent, sample_icp_profile, sample_leads):
        """Test fallback validation using adaptive scoring"""
        with patch.object(agent.adaptive_scoring, 'score_lead') as mock_score:
            # Setup mocks
            mock_score.side_effect = [0.8, 0.3, 0.6]  # Different scores for each lead
            
            # Execute
            result = await agent._fallback_validation(sample_leads, sample_icp_profile)
            
            # Assertions
            assert len(result) == 3
            assert all("validation_score" in lead for lead in result)
            assert all("is_validated" in lead for lead in result)
            assert all("validation_reasons" in lead for lead in result)
            assert all("confidence" in lead for lead in result)
            
            # Check scores match mock values
            assert result[0]["validation_score"] == 0.8
            assert result[1]["validation_score"] == 0.3
            assert result[2]["validation_score"] == 0.6
            
            # Check validation status based on threshold
            assert result[0]["is_validated"] is True  # 0.8 > 0.7
            assert result[1]["is_validated"] is False  # 0.3 < 0.7
            assert result[2]["is_validated"] is False  # 0.6 < 0.7
            
            mock_score.assert_called()
    
    def test_parse_validation_results(self, agent):
        """Test validation results parsing"""
        response = json.dumps({
            "validations": [
                {
                    "company_name": "TechCorp",
                    "validation_score": 0.9,
                    "is_validated": True,
                    "validation_reasons": ["Matches industry", "Matches company size"],
                    "confidence": 0.95
                },
                {
                    "company_name": "RetailCorp",
                    "validation_score": 0.3,
                    "is_validated": False,
                    "validation_reasons": ["Wrong industry"],
                    "confidence": 0.85
                }
            ]
        })
        
        result = agent._parse_validation_results(response)
        
        # Assertions
        assert len(result) == 2
        assert all("validation_score" in lead for lead in result)
        assert all("is_validated" in lead for lead in result)
        assert all("validation_reasons" in lead for lead in result)
        assert all("confidence" in lead for lead in result)
        
        # Check specific values
        tech_corp = next(lead for lead in result if lead["company_name"] == "TechCorp")
        assert tech_corp["validation_score"] == 0.9
        assert tech_corp["is_validated"] is True
        assert tech_corp["confidence"] == 0.95
        
        retail_corp = next(lead for lead in result if lead["company_name"] == "RetailCorp")
        assert retail_corp["validation_score"] == 0.3
        assert retail_corp["is_validated"] is False
        assert retail_corp["confidence"] == 0.85
    
    def test_parse_validation_results_invalid_json(self, agent):
        """Test validation results parsing with invalid JSON"""
        response = "Invalid JSON response"
        
        result = agent._parse_validation_results(response)
        
        # Should return empty list
        assert result == []
    
    def test_parse_validation_results_missing_keys(self, agent):
        """Test validation results parsing with missing keys"""
        response = json.dumps({
            "validations": [
                {
                    "company_name": "TechCorp",
                    "validation_score": 0.9
                    # Missing other required keys
                }
            ]
        })
        
        result = agent._parse_validation_results(response)
        
        # Should return empty list due to missing keys
        assert result == []
    
    def test_build_validation_prompt(self, agent, sample_icp_profile, sample_leads):
        """Test validation prompt building"""
        result = agent._build_validation_prompt(sample_icp_profile, sample_leads)
        
        # Assertions
        assert "ICP Profile:" in result
        assert "Leads to Validate:" in result
        assert "technology" in result
        assert "mid-size" in result
        assert "San Francisco" in result
        assert "TechCorp" in result
        assert "RetailCorp" in result
        assert "StartupCorp" in result
    
    def test_calculate_validation_metrics(self, agent):
        """Test validation metrics calculation"""
        validated_leads = [
            {"validation_score": 0.9, "is_validated": True},
            {"validation_score": 0.8, "is_validated": True},
            {"validation_score": 0.6, "is_validated": False},
            {"validation_score": 0.3, "is_validated": False}
        ]
        
        result = agent._calculate_validation_metrics(validated_leads)
        
        # Assertions
        assert "total_leads" in result
        assert "validated_leads" in result
        assert "validation_rate" in result
        assert "average_score" in result
        assert "high_quality_leads" in result
        assert "medium_quality_leads" in result
        assert "low_quality_leads" in result
        
        assert result["total_leads"] == 4
        assert result["validated_leads"] == 2
        assert result["validation_rate"] == 0.5
        assert result["average_score"] == 0.65
        assert result["high_quality_leads"] == 2  # scores >= 0.8
        assert result["medium_quality_leads"] == 1  # scores >= 0.5 and < 0.8
        assert result["low_quality_leads"] == 1  # scores < 0.5
    
    def test_generate_validation_suggestions(self, agent, sample_icp_profile):
        """Test validation suggestions generation"""
        validation_issues = [
            "Wrong industry: retail instead of technology",
            "Wrong company size: large instead of mid-size",
            "Wrong location: New York instead of San Francisco"
        ]
        
        result = agent._generate_validation_suggestions(validation_issues, sample_icp_profile)
        
        # Assertions
        assert "suggestions" in result
        assert "improvements" in result
        assert "next_steps" in result
        
        assert len(result["suggestions"]) > 0
        assert len(result["improvements"]) > 0
        assert len(result["next_steps"]) > 0
        
        # Check that suggestions are relevant to the issues
        suggestions_text = " ".join(result["suggestions"])
        assert "industry" in suggestions_text.lower()
        assert "company size" in suggestions_text.lower()
        assert "location" in suggestions_text.lower()
    
    @pytest.mark.asyncio
    async def test_call_model(self, agent, sample_icp_profile, sample_leads):
        """Test model calling functionality"""
        with patch.object(agent, '_build_validation_prompt') as mock_build_prompt, \
             patch.object(agent, '_call_openai_api') as mock_call_api:
            
            # Setup mocks
            mock_prompt = "Test validation prompt"
            mock_build_prompt.return_value = mock_prompt
            
            mock_response = json.dumps({
                "validations": [
                    {"company_name": "TechCorp", "validation_score": 0.9, "is_validated": True}
                ]
            })
            mock_call_api.return_value = mock_response
            
            # Execute
            result = await agent._call_model(sample_icp_profile, sample_leads)
            
            # Assertions
            assert result == mock_response
            mock_build_prompt.assert_called_once_with(sample_icp_profile, sample_leads)
            mock_call_api.assert_called_once()
    
    def test_validate_lead_data(self, agent):
        """Test lead data validation"""
        valid_lead = {
            "company_name": "TechCorp",
            "industry": "technology",
            "company_size": "mid-size",
            "website": "techcorp.com"
        }
        
        invalid_lead = {
            "company_name": "",
            "industry": "technology"
            # Missing required fields
        }
        
        # Test valid lead
        result_valid = agent._validate_lead_data(valid_lead)
        assert result_valid is True
        
        # Test invalid lead
        result_invalid = agent._validate_lead_data(invalid_lead)
        assert result_invalid is False
    
    def test_extract_validation_issues(self, agent):
        """Test validation issues extraction"""
        validation_reasons = [
            "Matches industry",
            "Wrong company size",
            "Matches location",
            "Wrong technology stack"
        ]
        
        result = agent._extract_validation_issues(validation_reasons)
        
        # Assertions
        assert len(result) == 2  # Only "Wrong" reasons should be extracted
        assert "Wrong company size" in result
        assert "Wrong technology stack" in result
        assert "Matches industry" not in result
        assert "Matches location" not in result

if __name__ == "__main__":
    pytest.main([__file__])
