"""
Test AI Orchestrator Lead Discovery Workflows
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

from core.ai_orchestrator import AIOrchestrator
from data.ai_schemas import ICPProfile, LeadSearchParameters, LeadDiscoveryResult, LeadValidationResult

class TestAIOrchestratorLeadDiscovery:
    """Test cases for AI Orchestrator Lead Discovery workflows"""
    
    @pytest.fixture
    def orchestrator(self):
        """Create an AIOrchestrator instance for testing"""
        return AIOrchestrator()
    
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
    
    @pytest.fixture
    def sample_leads(self):
        """Sample leads for testing"""
        return [
            {
                "company_name": "TechCorp",
                "industry": "technology",
                "company_size": "mid-size",
                "location": "San Francisco, CA",
                "website": "https://techcorp.com",
                "source": "web"
            },
            {
                "company_name": "DataFlow",
                "industry": "technology",
                "company_size": "mid-size",
                "location": "San Francisco, CA",
                "website": "https://dataflow.com",
                "source": "social"
            }
        ]
    
    @pytest.mark.asyncio
    async def test_discover_leads_workflow_success(self, orchestrator, sample_icp_profile, sample_search_parameters):
        """Test successful lead discovery workflow"""
        with patch.object(orchestrator, '_create_discovery_session') as mock_create_session, \
             patch.object(orchestrator, '_generate_discovery_prompts') as mock_generate_prompts, \
             patch.object(orchestrator, '_execute_multi_source_search') as mock_search, \
             patch.object(orchestrator, '_validate_and_score_leads') as mock_validate, \
             patch.object(orchestrator, '_update_session_results') as mock_update, \
             patch.object(orchestrator, '_generate_discovery_metrics') as mock_metrics, \
             patch.object(orchestrator, '_store_discovery_session') as mock_store:
            
            # Setup mocks
            mock_session = Mock()
            mock_session.id = 1
            mock_create_session.return_value = mock_session
            
            mock_prompts = {
                "web": ["Find mid-size tech companies"],
                "social": ["Find CTOs on LinkedIn"],
                "industry": ["Search tech industry databases"]
            }
            mock_generate_prompts.return_value = mock_prompts
            
            mock_search_results = [
                {"company_name": "TechCorp", "source": "web", "website": "https://techcorp.com"},
                {"company_name": "DataFlow", "source": "social", "linkedin": "https://linkedin.com/dataflow"}
            ]
            mock_search.return_value = mock_search_results
            
            mock_validated_leads = [
                {"company_name": "TechCorp", "validation_score": 0.9, "is_validated": True},
                {"company_name": "DataFlow", "validation_score": 0.8, "is_validated": True}
            ]
            mock_validate.return_value = mock_validated_leads
            
            mock_metrics_result = {
                "total_leads_found": 2,
                "validated_leads": 2,
                "validation_rate": 1.0,
                "average_score": 0.85,
                "high_quality_leads": 2,
                "medium_quality_leads": 0,
                "low_quality_leads": 0
            }
            mock_metrics.return_value = mock_metrics_result
            
            # Execute
            result = await orchestrator.discover_leads_workflow(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result["status"] == "completed"
            assert result["total_leads_found"] == 2
            assert result["validated_leads"] == 2
            assert result["validation_rate"] == 1.0
            assert len(result["discovered_leads"]) == 2
            assert result["session_id"] == "1"
            assert result["search_strategies"] == mock_prompts
            assert result["sources_used"] == ["web", "social"]
            assert result["validation_metrics"] == mock_metrics_result
            
            # Verify method calls
            mock_create_session.assert_called_once_with(sample_icp_profile, sample_search_parameters)
            mock_generate_prompts.assert_called_once_with(sample_icp_profile, sample_search_parameters)
            mock_search.assert_called_once_with(sample_icp_profile, sample_search_parameters, mock_prompts)
            mock_validate.assert_called_once_with(mock_search_results, sample_icp_profile)
            mock_update.assert_called_once_with(mock_session, mock_validated_leads, mock_metrics_result)
            mock_metrics.assert_called_once_with(mock_validated_leads)
            mock_store.assert_called_once_with(mock_session)
    
    @pytest.mark.asyncio
    async def test_discover_leads_workflow_failure(self, orchestrator, sample_icp_profile, sample_search_parameters):
        """Test lead discovery workflow failure handling"""
        with patch.object(orchestrator, '_create_discovery_session') as mock_create_session:
            # Mock failure
            mock_create_session.side_effect = Exception("Database error")
            
            # Execute
            result = await orchestrator.discover_leads_workflow(sample_icp_profile, sample_search_parameters)
            
            # Assertions
            assert result["status"] == "failed"
            assert "error" in result
            assert result["session_id"] is None
            assert result["discovered_leads"] == []
            assert result["total_leads_found"] == 0
            assert result["validated_leads"] == 0
    
    @pytest.mark.asyncio
    async def test_validate_leads_workflow_success(self, orchestrator, sample_icp_profile, sample_leads):
        """Test successful lead validation workflow"""
        with patch.object(orchestrator, '_validate_and_score_leads') as mock_validate, \
             patch.object(orchestrator, '_calculate_validation_metrics') as mock_metrics, \
             patch.object(orchestrator, '_extract_validation_issues') as mock_issues, \
             patch.object(orchestrator, '_generate_validation_suggestions') as mock_suggestions, \
             patch.object(orchestrator, '_store_validation_results') as mock_store:
            
            # Setup mocks
            mock_validated_leads = [
                {"company_name": "TechCorp", "validation_score": 0.9, "is_validated": True},
                {"company_name": "DataFlow", "validation_score": 0.8, "is_validated": True}
            ]
            mock_validate.return_value = mock_validated_leads
            
            mock_metrics_result = {
                "total_leads": 2,
                "validated_leads": 2,
                "validation_rate": 1.0,
                "average_score": 0.85,
                "high_quality_leads": 2,
                "medium_quality_leads": 0,
                "low_quality_leads": 0
            }
            mock_metrics.return_value = mock_metrics_result
            
            mock_issues_result = []
            mock_issues.return_value = mock_issues_result
            
            mock_suggestions_result = {
                "suggestions": ["All leads match the ICP criteria well"],
                "improvements": ["Try different search terms"],
                "next_steps": ["Contact the validated leads"]
            }
            mock_suggestions.return_value = mock_suggestions_result
            
            # Execute
            result = await orchestrator.validate_leads_workflow(sample_leads, sample_icp_profile)
            
            # Assertions
            assert result["status"] == "completed"
            assert result["validated_leads"] == mock_validated_leads
            assert result["validation_metrics"] == mock_metrics_result
            assert result["validation_issues"] == mock_issues_result
            assert result["suggestions"] == mock_suggestions_result["suggestions"]
            assert result["improvements"] == mock_suggestions_result["improvements"]
            assert result["next_steps"] == mock_suggestions_result["next_steps"]
            
            # Verify method calls
            mock_validate.assert_called_once_with(sample_leads, sample_icp_profile)
            mock_metrics.assert_called_once_with(mock_validated_leads)
            mock_issues.assert_called_once_with(mock_validated_leads)
            mock_suggestions.assert_called_once_with(mock_issues_result, sample_icp_profile)
            mock_store.assert_called_once_with(mock_validated_leads)
    
    @pytest.mark.asyncio
    async def test_validate_leads_workflow_failure(self, orchestrator, sample_icp_profile, sample_leads):
        """Test lead validation workflow failure handling"""
        with patch.object(orchestrator, '_validate_and_score_leads') as mock_validate:
            # Mock failure
            mock_validate.side_effect = Exception("Validation error")
            
            # Execute
            result = await orchestrator.validate_leads_workflow(sample_leads, sample_icp_profile)
            
            # Assertions
            assert result["status"] == "failed"
            assert "error" in result
            assert result["validated_leads"] == []
            assert result["validation_metrics"] == {}
            assert result["validation_issues"] == []
            assert result["suggestions"] == []
            assert result["improvements"] == []
            assert result["next_steps"] == []
    
    @pytest.mark.asyncio
    async def test_get_discovery_sessions_success(self, orchestrator):
        """Test successful discovery sessions retrieval"""
        with patch.object(orchestrator, '_get_discovery_sessions') as mock_get_sessions:
            # Setup mock
            mock_sessions = [
                {
                    "id": 1,
                    "icp_profile_id": 1,
                    "search_parameters": {"max_leads": 100},
                    "leads_found": 50,
                    "leads_validated": 35,
                    "created_at": datetime.now()
                },
                {
                    "id": 2,
                    "icp_profile_id": 2,
                    "search_parameters": {"max_leads": 200},
                    "leads_found": 100,
                    "leads_validated": 80,
                    "created_at": datetime.now()
                }
            ]
            mock_get_sessions.return_value = mock_sessions
            
            # Execute
            result = await orchestrator.get_discovery_sessions()
            
            # Assertions
            assert len(result) == 2
            assert result[0]["id"] == 1
            assert result[1]["id"] == 2
            
            mock_get_sessions.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_discovery_session_success(self, orchestrator):
        """Test successful discovery session retrieval"""
        with patch.object(orchestrator, '_get_discovery_session') as mock_get_session, \
             patch.object(orchestrator, '_get_discovery_session_leads') as mock_get_leads, \
             patch.object(orchestrator, '_get_discovery_session_metrics') as mock_get_metrics:
            
            # Setup mocks
            mock_session = {
                "id": 1,
                "icp_profile_id": 1,
                "search_parameters": {"max_leads": 100},
                "leads_found": 50,
                "leads_validated": 35,
                "created_at": datetime.now()
            }
            mock_get_session.return_value = mock_session
            
            mock_leads = [
                {"id": 1, "company_name": "TechCorp", "validation_score": 0.9},
                {"id": 2, "company_name": "DataFlow", "validation_score": 0.8}
            ]
            mock_get_leads.return_value = mock_leads
            
            mock_metrics = {
                "total_leads": 50,
                "validated_leads": 35,
                "validation_rate": 0.7
            }
            mock_get_metrics.return_value = mock_metrics
            
            # Execute
            result = await orchestrator.get_discovery_session(1)
            
            # Assertions
            assert result["session"] == mock_session
            assert result["leads"] == mock_leads
            assert result["metrics"] == mock_metrics
            
            mock_get_session.assert_called_once_with(1)
            mock_get_leads.assert_called_once_with(1)
            mock_get_metrics.assert_called_once_with(1)
    
    @pytest.mark.asyncio
    async def test_get_discovery_session_not_found(self, orchestrator):
        """Test discovery session retrieval when session not found"""
        with patch.object(orchestrator, '_get_discovery_session') as mock_get_session:
            # Setup mock
            mock_get_session.return_value = None
            
            # Execute
            result = await orchestrator.get_discovery_session(999)
            
            # Assertions
            assert result is None
            
            mock_get_session.assert_called_once_with(999)
    
    @pytest.mark.asyncio
    async def test_get_discovery_session_leads_success(self, orchestrator):
        """Test successful discovery session leads retrieval"""
        with patch.object(orchestrator, '_get_discovery_session_leads') as mock_get_leads:
            # Setup mock
            mock_leads = [
                {"id": 1, "company_name": "TechCorp", "validation_score": 0.9},
                {"id": 2, "company_name": "DataFlow", "validation_score": 0.8}
            ]
            mock_get_leads.return_value = mock_leads
            
            # Execute
            result = await orchestrator.get_discovery_session_leads(1)
            
            # Assertions
            assert result == mock_leads
            
            mock_get_leads.assert_called_once_with(1)
    
    @pytest.mark.asyncio
    async def test_get_discovery_session_metrics_success(self, orchestrator):
        """Test successful discovery session metrics retrieval"""
        with patch.object(orchestrator, '_get_discovery_session_metrics') as mock_get_metrics:
            # Setup mock
            mock_metrics = {
                "total_leads": 50,
                "validated_leads": 35,
                "validation_rate": 0.7,
                "average_score": 0.8
            }
            mock_get_metrics.return_value = mock_metrics
            
            # Execute
            result = await orchestrator.get_discovery_session_metrics(1)
            
            # Assertions
            assert result == mock_metrics
            
            mock_get_metrics.assert_called_once_with(1)
    
    @pytest.mark.asyncio
    async def test_get_data_sources_success(self, orchestrator):
        """Test successful data sources retrieval"""
        with patch.object(orchestrator, '_get_data_sources') as mock_get_sources:
            # Setup mock
            mock_sources = [
                {"id": 1, "name": "web_search", "type": "web", "is_active": True},
                {"id": 2, "name": "linkedin", "type": "social", "is_active": True}
            ]
            mock_get_sources.return_value = mock_sources
            
            # Execute
            result = await orchestrator.get_data_sources()
            
            # Assertions
            assert result == mock_sources
            
            mock_get_sources.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_data_source_success(self, orchestrator):
        """Test successful data source creation"""
        with patch.object(orchestrator, '_create_data_source') as mock_create_source:
            # Setup mock
            mock_source = {
                "id": 3,
                "name": "twitter",
                "type": "social",
                "is_active": True,
                "last_used": None
            }
            mock_create_source.return_value = mock_source
            
            # Execute
            result = await orchestrator.create_data_source("twitter", "social", True)
            
            # Assertions
            assert result == mock_source
            
            mock_create_source.assert_called_once_with("twitter", "social", True)
    
    def test_calculate_quality_distribution(self, orchestrator):
        """Test quality distribution calculation"""
        leads = [
            {"validation_score": 0.9, "is_validated": True},
            {"validation_score": 0.8, "is_validated": True},
            {"validation_score": 0.6, "is_validated": False},
            {"validation_score": 0.3, "is_validated": False}
        ]
        
        result = orchestrator._calculate_quality_distribution(leads)
        
        # Assertions
        assert "high_quality" in result
        assert "medium_quality" in result
        assert "low_quality" in result
        assert result["high_quality"] == 2  # scores >= 0.8
        assert result["medium_quality"] == 1  # scores >= 0.5 and < 0.8
        assert result["low_quality"] == 1  # scores < 0.5
    
    def test_calculate_validation_metrics(self, orchestrator):
        """Test validation metrics calculation"""
        leads = [
            {"validation_score": 0.9, "is_validated": True},
            {"validation_score": 0.8, "is_validated": True},
            {"validation_score": 0.6, "is_validated": False},
            {"validation_score": 0.3, "is_validated": False}
        ]
        
        result = orchestrator._calculate_validation_metrics(leads)
        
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
        assert result["high_quality_leads"] == 2
        assert result["medium_quality_leads"] == 1
        assert result["low_quality_leads"] == 1
    
    def test_extract_validation_issues(self, orchestrator):
        """Test validation issues extraction"""
        leads = [
            {"validation_reasons": ["Matches industry", "Matches company size"]},
            {"validation_reasons": ["Wrong industry", "Wrong company size"]},
            {"validation_reasons": ["Matches industry", "Wrong company size"]}
        ]
        
        result = orchestrator._extract_validation_issues(leads)
        
        # Assertions
        assert len(result) == 2  # Only "Wrong" reasons should be extracted
        assert "Wrong industry" in result
        assert "Wrong company size" in result
        assert "Matches industry" not in result
        assert "Matches company size" not in result
    
    def test_generate_validation_suggestions(self, orchestrator, sample_icp_profile):
        """Test validation suggestions generation"""
        validation_issues = [
            "Wrong industry: retail instead of technology",
            "Wrong company size: large instead of mid-size"
        ]
        
        result = orchestrator._generate_validation_suggestions(validation_issues, sample_icp_profile)
        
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

if __name__ == "__main__":
    pytest.main([__file__])
