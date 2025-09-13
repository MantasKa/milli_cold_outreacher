"""
Test ICP Prompt Generator
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import json

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.icp_prompt_generator import ICPPromptGenerator
from data.ai_schemas import ICPProfile, LeadSearchParameters

class TestICPPromptGenerator:
    """Test cases for ICPPromptGenerator"""
    
    @pytest.fixture
    def generator(self):
        """Create an ICPPromptGenerator instance for testing"""
        return ICPPromptGenerator()
    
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
    def sample_search_parameters(self):
        """Sample search parameters for testing"""
        return {
            "max_leads": 100,
            "search_depth": "medium",
            "sources": ["web", "social"],
            "validation_threshold": 0.7,
            "industry_focus": "technology",
            "location_focus": "San Francisco, CA",
            "company_size_focus": "mid-size",
            "technology_focus": ["Python", "AWS"],
            "pain_point_focus": ["scaling challenges"]
        }
    
    @pytest.mark.asyncio
    async def test_generate_search_prompts_success(self, generator, sample_icp_profile, sample_search_parameters):
        """Test successful search prompt generation"""
        with patch.object(generator, '_call_model') as mock_call_model, \
             patch.object(generator, '_validate_prompts') as mock_validate:
            
            # Mock model response
            mock_response = json.dumps({
                "web": [
                    "Find mid-size technology companies in San Francisco",
                    "Search for SaaS companies using Python and AWS",
                    "Look for companies with scaling challenges"
                ],
                "social": [
                    "Find CTOs at mid-size tech companies",
                    "Search for VP Engineering at Python companies",
                    "Look for engineering leaders discussing scaling"
                ],
                "industry": [
                    "Search tech industry databases for mid-size companies",
                    "Find companies in growth stage with 10M-50M revenue"
                ]
            })
            mock_call_model.return_value = mock_response
            mock_validate.return_value = True
            
            # Execute
            result = await generator.generate_search_prompts(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert "web" in result
            assert "social" in result
            assert "industry" in result
            assert len(result["web"]) == 3
            assert len(result["social"]) == 3
            assert len(result["industry"]) == 2
            
            # Verify prompts contain relevant information
            web_prompts = " ".join(result["web"])
            assert "technology" in web_prompts.lower()
            assert "mid-size" in web_prompts.lower()
            assert "san francisco" in web_prompts.lower()
            
            social_prompts = " ".join(result["social"])
            assert "cto" in social_prompts.lower()
            assert "vp engineering" in social_prompts.lower()
            
            industry_prompts = " ".join(result["industry"])
            assert "tech industry" in industry_prompts.lower()
            assert "growth stage" in industry_prompts.lower()
            
            mock_call_model.assert_called_once()
            mock_validate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_search_prompts_fallback(self, generator, sample_icp_profile, sample_search_parameters):
        """Test fallback to default prompts when model fails"""
        with patch.object(generator, '_call_model') as mock_call_model, \
             patch.object(generator, '_get_default_prompts') as mock_default:
            
            # Mock model failure
            mock_call_model.side_effect = Exception("Model error")
            mock_default.return_value = {
                "web": ["Default web prompt"],
                "social": ["Default social prompt"],
                "industry": ["Default industry prompt"]
            }
            
            # Execute
            result = await generator.generate_search_prompts(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert "web" in result
            assert "social" in result
            assert "industry" in result
            assert result["web"] == ["Default web prompt"]
            assert result["social"] == ["Default social prompt"]
            assert result["industry"] == ["Default industry prompt"]
            
            mock_call_model.assert_called_once()
            mock_default.assert_called_once_with(sample_icp_profile, sample_search_parameters)
    
    @pytest.mark.asyncio
    async def test_generate_search_prompts_validation_failure(self, generator, sample_icp_profile, sample_search_parameters):
        """Test prompt validation failure handling"""
        with patch.object(generator, '_call_model') as mock_call_model, \
             patch.object(generator, '_validate_prompts') as mock_validate, \
             patch.object(generator, '_get_default_prompts') as mock_default:
            
            # Mock model response
            mock_response = json.dumps({
                "web": ["Invalid prompt"],
                "social": ["Another invalid prompt"]
            })
            mock_call_model.return_value = mock_response
            mock_validate.return_value = False  # Validation fails
            mock_default.return_value = {
                "web": ["Default web prompt"],
                "social": ["Default social prompt"],
                "industry": ["Default industry prompt"]
            }
            
            # Execute
            result = await generator.generate_search_prompts(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result["web"] == ["Default web prompt"]
            assert result["social"] == ["Default social prompt"]
            assert result["industry"] == ["Default industry prompt"]
            
            mock_call_model.assert_called_once()
            mock_validate.assert_called_once()
            mock_default.assert_called_once()
    
    def test_get_default_prompts(self, generator, sample_icp_profile, sample_search_parameters):
        """Test default prompt generation"""
        result = generator._get_default_prompts(sample_icp_profile, sample_search_parameters)
        
        # Assertions
        assert "web" in result
        assert "social" in result
        assert "industry" in result
        
        # Check that prompts contain ICP information
        web_prompts = " ".join(result["web"])
        assert "technology" in web_prompts.lower()
        assert "mid-size" in web_prompts.lower()
        
        social_prompts = " ".join(result["social"])
        assert "cto" in social_prompts.lower()
        assert "vp engineering" in social_prompts.lower()
        
        industry_prompts = " ".join(result["industry"])
        assert "industry" in industry_prompts.lower()
    
    def test_validate_prompts_success(self, generator):
        """Test successful prompt validation"""
        prompts = {
            "web": ["Find tech companies", "Search for SaaS companies"],
            "social": ["Find CTOs", "Search for engineering leaders"],
            "industry": ["Search industry databases"]
        }
        
        result = generator._validate_prompts(prompts)
        assert result is True
    
    def test_validate_prompts_failure_empty(self, generator):
        """Test prompt validation failure with empty prompts"""
        prompts = {
            "web": [],
            "social": ["Find CTOs"],
            "industry": ["Search industry databases"]
        }
        
        result = generator._validate_prompts(prompts)
        assert result is False
    
    def test_validate_prompts_failure_missing_source(self, generator):
        """Test prompt validation failure with missing source"""
        prompts = {
            "web": ["Find tech companies"],
            "social": ["Find CTOs"]
            # Missing "industry" source
        }
        
        result = generator._validate_prompts(prompts)
        assert result is False
    
    def test_validate_prompts_failure_invalid_content(self, generator):
        """Test prompt validation failure with invalid content"""
        prompts = {
            "web": [""],  # Empty string
            "social": ["Find CTOs"],
            "industry": ["Search industry databases"]
        }
        
        result = generator._validate_prompts(prompts)
        assert result is False
    
    def test_build_prompt_context(self, generator, sample_icp_profile, sample_search_parameters):
        """Test prompt context building"""
        result = generator._build_prompt_context(sample_icp_profile, sample_search_parameters)
        
        # Assertions
        assert "ICP Profile:" in result
        assert "Search Parameters:" in result
        assert "technology" in result
        assert "mid-size" in result
        assert "San Francisco" in result
        assert "CTO" in result
        assert "VP Engineering" in result
        assert "scaling challenges" in result
        assert "Python" in result
        assert "AWS" in result
        assert "100" in result  # max_leads
        assert "medium" in result  # search_depth
    
    def test_extract_prompts_from_response_success(self, generator):
        """Test successful prompt extraction from model response"""
        response = json.dumps({
            "web": ["Find tech companies", "Search for SaaS companies"],
            "social": ["Find CTOs", "Search for engineering leaders"],
            "industry": ["Search industry databases"]
        })
        
        result = generator._extract_prompts_from_response(response)
        
        # Assertions
        assert "web" in result
        assert "social" in result
        assert "industry" in result
        assert len(result["web"]) == 2
        assert len(result["social"]) == 2
        assert len(result["industry"]) == 1
    
    def test_extract_prompts_from_response_invalid_json(self, generator):
        """Test prompt extraction with invalid JSON"""
        response = "Invalid JSON response"
        
        result = generator._extract_prompts_from_response(response)
        
        # Should return empty prompts
        assert result == {"web": [], "social": [], "industry": []}
    
    def test_extract_prompts_from_response_missing_keys(self, generator):
        """Test prompt extraction with missing keys"""
        response = json.dumps({
            "web": ["Find tech companies"]
            # Missing "social" and "industry" keys
        })
        
        result = generator._extract_prompts_from_response(response)
        
        # Should return empty prompts for missing keys
        assert "web" in result
        assert "social" in result
        assert "industry" in result
        assert len(result["web"]) == 1
        assert len(result["social"]) == 0
        assert len(result["industry"]) == 0
    
    @pytest.mark.asyncio
    async def test_call_model(self, generator, sample_icp_profile, sample_search_parameters):
        """Test model calling functionality"""
        with patch.object(generator, '_build_prompt_context') as mock_build_context, \
             patch.object(generator, '_call_openai_api') as mock_call_api:
            
            # Setup mocks
            mock_context = "Test context"
            mock_build_context.return_value = mock_context
            
            mock_response = json.dumps({
                "web": ["Find tech companies"],
                "social": ["Find CTOs"],
                "industry": ["Search industry databases"]
            })
            mock_call_api.return_value = mock_response
            
            # Execute
            result = await generator._call_model(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result == mock_response
            mock_build_context.assert_called_once_with(sample_icp_profile, sample_search_parameters)
            mock_call_api.assert_called_once()

if __name__ == "__main__":
    pytest.main([__file__])
