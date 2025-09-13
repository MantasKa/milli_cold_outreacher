"""
Test Lead Discovery Agent
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
import json

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.lead_discovery_agent import LeadDiscoveryAgent
from data.ai_schemas import ICPProfile, LeadSearchParameters

class TestLeadDiscoveryAgent:
    """Test cases for LeadDiscoveryAgent"""
    
    @pytest.fixture
    def agent(self):
        """Create a LeadDiscoveryAgent instance for testing"""
        return LeadDiscoveryAgent()
    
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
            "budget_range": "mid-market"
        }
    
    @pytest.fixture
    def sample_search_parameters(self):
        """Sample search parameters for testing"""
        return {
            "max_leads": 100,
            "search_depth": "medium",
            "sources": ["web", "social"],
            "validation_threshold": 0.7
        }
    
    @pytest.mark.asyncio
    async def test_discover_leads_success(self, agent, sample_icp_profile, sample_search_parameters):
        """Test successful lead discovery"""
        # Mock the dependencies
        with patch.object(agent, '_create_discovery_session') as mock_create_session, \
             patch.object(agent, '_generate_discovery_prompts') as mock_generate_prompts, \
             patch.object(agent, '_execute_multi_source_search') as mock_search, \
             patch.object(agent, '_validate_and_score_leads') as mock_validate, \
             patch.object(agent, '_update_session_results') as mock_update, \
             patch.object(agent, '_generate_discovery_metrics') as mock_metrics:
            
            # Setup mocks
            mock_session = Mock()
            mock_session.id = 1
            mock_create_session.return_value = mock_session
            
            mock_generate_prompts.return_value = {
                "web": ["Find mid-size tech companies"],
                "social": ["Find CTOs on LinkedIn"]
            }
            
            mock_search.return_value = [
                {"company_name": "TechCorp", "industry": "technology", "source": "web"},
                {"company_name": "DataFlow", "industry": "technology", "source": "social"}
            ]
            
            mock_validate.return_value = [
                {"company_name": "TechCorp", "validation_score": 0.8, "is_validated": True},
                {"company_name": "DataFlow", "validation_score": 0.9, "is_validated": True}
            ]
            
            mock_metrics.return_value = {
                "total_leads_found": 2,
                "validated_leads": 2,
                "validation_rate": 1.0
            }
            
            # Execute
            result = await agent.discover_leads(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result["status"] == "completed"
            assert result["total_leads_found"] == 2
            assert result["validated_leads"] == 2
            assert len(result["discovered_leads"]) == 2
            assert result["session_id"] == "1"
            
            # Verify method calls
            mock_create_session.assert_called_once_with(sample_icp_profile, sample_search_parameters)
            mock_generate_prompts.assert_called_once_with(sample_icp_profile, sample_search_parameters)
            mock_search.assert_called_once()
            mock_validate.assert_called_once()
            mock_update.assert_called_once()
            mock_metrics.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_discover_leads_failure(self, agent, sample_icp_profile, sample_search_parameters):
        """Test lead discovery failure handling"""
        # Mock failure
        with patch.object(agent, '_create_discovery_session') as mock_create_session:
            mock_create_session.side_effect = Exception("Database error")
            
            # Execute
            result = await agent.discover_leads(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result["status"] == "failed"
            assert "error" in result
            assert result["session_id"] is None
    
    @pytest.mark.asyncio
    async def test_generate_discovery_prompts(self, agent, sample_icp_profile, sample_search_parameters):
        """Test discovery prompt generation"""
        with patch.object(agent, '_call_model') as mock_call_model, \
             patch.object(agent, '_update_session_prompts') as mock_update:
            
            # Mock model response
            mock_response = json.dumps({
                "web": ["Find mid-size tech companies", "Search for SaaS companies"],
                "social": ["Find CTOs on LinkedIn", "Search for VP Engineering"],
                "industry": ["Search tech industry databases"]
            })
            mock_call_model.return_value = mock_response
            
            # Execute
            prompts = await agent._generate_discovery_prompts(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert "web" in prompts
            assert "social" in prompts
            assert "industry" in prompts
            assert len(prompts["web"]) == 2
            assert len(prompts["social"]) == 2
            assert len(prompts["industry"]) == 1
            
            mock_call_model.assert_called_once()
            mock_update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_multi_source_search(self, agent, sample_icp_profile, sample_search_parameters):
        """Test multi-source search execution"""
        prompts = {
            "web": ["Find mid-size tech companies"],
            "social": ["Find CTOs on LinkedIn"],
            "industry": ["Search tech databases"]
        }
        
        with patch.object(agent, '_search_web_sources') as mock_web, \
             patch.object(agent, '_search_social_sources') as mock_social, \
             patch.object(agent, '_search_industry_sources') as mock_industry, \
             patch.object(agent, '_deduplicate_leads') as mock_dedup:
            
            # Setup mocks
            mock_web.return_value = [{"company_name": "WebCorp", "source": "web"}]
            mock_social.return_value = [{"company_name": "SocialCorp", "source": "social"}]
            mock_industry.return_value = [{"company_name": "IndustryCorp", "source": "industry"}]
            
            mock_dedup.return_value = [
                {"company_name": "WebCorp", "source": "web"},
                {"company_name": "SocialCorp", "source": "social"},
                {"company_name": "IndustryCorp", "source": "industry"}
            ]
            
            # Execute
            result = await agent._execute_multi_source_search(sample_icp_profile, sample_search_parameters, prompts)
            
            # Assertions
            assert len(result) == 3
            assert all(lead["source"] in ["web", "social", "industry"] for lead in result)
            
            # Verify method calls
            mock_web.assert_called_once()
            mock_social.assert_called_once()
            mock_industry.assert_called_once()
            mock_dedup.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_validate_and_score_leads(self, agent, sample_icp_profile):
        """Test lead validation and scoring"""
        leads = [
            {"company_name": "TechCorp", "industry": "technology", "company_size": "mid-size"},
            {"company_name": "RetailCorp", "industry": "retail", "company_size": "large"}
        ]
        
        with patch.object(agent.adaptive_scoring, 'score_lead') as mock_score, \
             patch.object(agent, '_store_discovered_lead') as mock_store:
            
            # Setup mocks
            mock_score.side_effect = [0.8, 0.3]  # First lead good, second lead poor
            
            # Execute
            result = await agent._validate_and_score_leads(leads, sample_icp_profile)
            
            # Assertions
            assert len(result) == 1  # Only the first lead should pass validation
            assert result[0]["company_name"] == "TechCorp"
            assert result[0]["validation_score"] == 0.8
            assert result[0]["is_validated"] is True
            
            # Verify method calls
            assert mock_score.call_count == 2
            mock_store.assert_called_once()
    
    def test_deduplicate_leads(self, agent):
        """Test lead deduplication"""
        leads = [
            {"company_name": "TechCorp", "website": "techcorp.com"},
            {"company_name": "TechCorp", "website": "techcorp.com"},  # Duplicate
            {"company_name": "DataFlow", "website": "dataflow.com"},
            {"company_name": "TechCorp", "website": "techcorp.io"},  # Different domain
            {"company_name": "", "website": "empty.com"}  # Empty name
        ]
        
        result = agent._deduplicate_leads(leads)
        
        # Assertions
        assert len(result) == 3  # Should remove duplicate and empty name
        company_names = [lead["company_name"] for lead in result]
        assert "TechCorp" in company_names
        assert "DataFlow" in company_names
        assert company_names.count("TechCorp") == 1  # No duplicates
    
    def test_get_default_prompts(self, agent):
        """Test default prompt generation"""
        icp_profile = {
            "industry": "technology",
            "company_size": "mid-size",
            "decision_makers": ["CTO"],
            "pain_points": ["scaling issues"]
        }
        
        result = agent._get_default_prompts(icp_profile)
        
        # Assertions
        assert "web" in result
        assert "social" in result
        assert "industry" in result
        assert all(isinstance(prompts, list) for prompts in result.values())
        assert all(len(prompts) > 0 for prompts in result.values())
    
    @pytest.mark.asyncio
    async def test_get_discovery_session(self, agent):
        """Test getting discovery session details"""
        session_id = 1
        
        with patch.object(agent, '_get_discovery_session') as mock_get_session:
            # Mock session data
            mock_session_data = {
                "id": 1,
                "icp_profile_id": 1,
                "search_parameters": {"max_leads": 100},
                "leads_found": 50,
                "leads_validated": 35,
                "created_at": datetime.now()
            }
            mock_get_session.return_value = mock_session_data
            
            # Execute
            result = await agent.get_discovery_session(session_id)
            
            # Assertions
            assert result is not None
            assert result["session"]["id"] == 1
            assert result["session"]["leads_found"] == 50
            assert result["session"]["leads_validated"] == 35

if __name__ == "__main__":
    pytest.main([__file__])
