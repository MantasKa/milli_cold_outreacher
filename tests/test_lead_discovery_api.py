"""
Test Lead Discovery API Endpoints
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
from fastapi import FastAPI
import json

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from api.ai_endpoints import router
from data.ai_schemas import ICPProfile, LeadSearchParameters, LeadDiscoveryResult, LeadValidationResult

# Create a test FastAPI app
app = FastAPI()
app.include_router(router)

class TestLeadDiscoveryAPI:
    """Test cases for Lead Discovery API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create a test client"""
        return TestClient(app)
    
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
    
    def test_discover_leads_success(self, client, sample_icp_profile, sample_search_parameters):
        """Test successful lead discovery endpoint"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_result = {
                "status": "completed",
                "discovered_leads": [
                    {
                        "company_name": "TechCorp",
                        "industry": "technology",
                        "company_size": "mid-size",
                        "location": "San Francisco, CA",
                        "website": "https://techcorp.com",
                        "source": "web",
                        "validation_score": 0.9,
                        "is_validated": True
                    }
                ],
                "search_strategies": [
                    {
                        "source": "web",
                        "prompts": ["Find mid-size tech companies"],
                        "leads_found": 1
                    }
                ],
                "sources_used": ["web"],
                "total_leads_found": 1,
                "high_quality_leads": 1,
                "validation_metrics": {
                    "total_leads": 1,
                    "validated_leads": 1,
                    "validation_rate": 1.0,
                    "average_score": 0.9
                },
                "discovery_time": 30.5,
                "quality_distribution": {
                    "high_quality": 1,
                    "medium_quality": 0,
                    "low_quality": 0
                }
            }
            mock_orchestrator.discover_leads_workflow.return_value = mock_result
            
            # Execute
            response = client.post(
                "/leads/discover",
                json={
                    "icp_profile": sample_icp_profile,
                    "search_parameters": sample_search_parameters
                }
            )
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "completed"
            assert len(data["discovered_leads"]) == 1
            assert data["total_leads_found"] == 1
            assert data["high_quality_leads"] == 1
            assert data["validation_rate"] == 1.0
            
            mock_orchestrator.discover_leads_workflow.assert_called_once()
    
    def test_discover_leads_failure(self, client, sample_icp_profile, sample_search_parameters):
        """Test lead discovery endpoint failure handling"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator failure
            mock_orchestrator.discover_leads_workflow.side_effect = Exception("Discovery failed")
            
            # Execute
            response = client.post(
                "/leads/discover",
                json={
                    "icp_profile": sample_icp_profile,
                    "search_parameters": sample_search_parameters
                }
            )
            
            # Assertions
            assert response.status_code == 500
            data = response.json()
            assert "error" in data
            assert "Discovery failed" in data["error"]
    
    def test_discover_leads_invalid_input(self, client):
        """Test lead discovery endpoint with invalid input"""
        # Execute with invalid input
        response = client.post(
            "/leads/discover",
            json={
                "icp_profile": {},  # Empty ICP profile
                "search_parameters": {
                    "max_leads": -1,  # Invalid max_leads
                    "search_depth": "invalid",  # Invalid search_depth
                    "sources": [],  # Empty sources
                    "validation_threshold": 1.5  # Invalid threshold
                }
            }
        )
        
        # Assertions
        assert response.status_code == 422  # Validation error
    
    def test_validate_leads_success(self, client, sample_icp_profile, sample_leads):
        """Test successful lead validation endpoint"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_result = {
                "status": "completed",
                "validated_leads": [
                    {
                        "company_name": "TechCorp",
                        "industry": "technology",
                        "company_size": "mid-size",
                        "location": "San Francisco, CA",
                        "website": "https://techcorp.com",
                        "source": "web",
                        "validation_score": 0.9,
                        "is_validated": True,
                        "validation_reasons": ["Matches industry", "Matches company size"],
                        "confidence": 0.95
                    },
                    {
                        "company_name": "DataFlow",
                        "industry": "technology",
                        "company_size": "mid-size",
                        "location": "San Francisco, CA",
                        "website": "https://dataflow.com",
                        "source": "social",
                        "validation_score": 0.8,
                        "is_validated": True,
                        "validation_reasons": ["Matches industry", "Matches company size"],
                        "confidence": 0.85
                    }
                ],
                "validation_metrics": {
                    "total_leads": 2,
                    "validated_leads": 2,
                    "validation_rate": 1.0,
                    "average_score": 0.85,
                    "high_quality_leads": 2,
                    "medium_quality_leads": 0,
                    "low_quality_leads": 0
                },
                "validation_issues": [],
                "suggestions": [
                    "All leads match the ICP criteria well",
                    "Consider expanding search to find more leads"
                ],
                "improvements": [
                    "Try different search terms",
                    "Include more data sources"
                ],
                "next_steps": [
                    "Contact the validated leads",
                    "Set up follow-up campaigns"
                ]
            }
            mock_orchestrator.validate_leads_workflow.return_value = mock_result
            
            # Execute
            response = client.post(
                "/leads/validate",
                json={
                    "leads": sample_leads,
                    "icp_profile": sample_icp_profile
                }
            )
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "completed"
            assert len(data["validated_leads"]) == 2
            assert data["validation_rate"] == 1.0
            assert data["average_score"] == 0.85
            assert len(data["suggestions"]) > 0
            
            mock_orchestrator.validate_leads_workflow.assert_called_once()
    
    def test_validate_leads_failure(self, client, sample_icp_profile, sample_leads):
        """Test lead validation endpoint failure handling"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator failure
            mock_orchestrator.validate_leads_workflow.side_effect = Exception("Validation failed")
            
            # Execute
            response = client.post(
                "/leads/validate",
                json={
                    "leads": sample_leads,
                    "icp_profile": sample_icp_profile
                }
            )
            
            # Assertions
            assert response.status_code == 500
            data = response.json()
            assert "error" in data
            assert "Validation failed" in data["error"]
    
    def test_validate_leads_invalid_input(self, client, sample_icp_profile):
        """Test lead validation endpoint with invalid input"""
        # Execute with invalid input
        response = client.post(
            "/leads/validate",
            json={
                "leads": [],  # Empty leads list
                "icp_profile": {}  # Empty ICP profile
            }
        )
        
        # Assertions
        assert response.status_code == 422  # Validation error
    
    def test_get_discovery_sessions_success(self, client):
        """Test successful discovery sessions retrieval"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_sessions = [
                {
                    "id": 1,
                    "icp_profile_id": 1,
                    "search_parameters": {"max_leads": 100},
                    "leads_found": 50,
                    "leads_validated": 35,
                    "created_at": "2024-01-01T00:00:00Z"
                },
                {
                    "id": 2,
                    "icp_profile_id": 2,
                    "search_parameters": {"max_leads": 200},
                    "leads_found": 100,
                    "leads_validated": 80,
                    "created_at": "2024-01-02T00:00:00Z"
                }
            ]
            mock_orchestrator.get_discovery_sessions.return_value = mock_sessions
            
            # Execute
            response = client.get("/leads/sessions")
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["id"] == 1
            assert data[1]["id"] == 2
            
            mock_orchestrator.get_discovery_sessions.assert_called_once()
    
    def test_get_discovery_sessions_failure(self, client):
        """Test discovery sessions retrieval failure handling"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator failure
            mock_orchestrator.get_discovery_sessions.side_effect = Exception("Database error")
            
            # Execute
            response = client.get("/leads/sessions")
            
            # Assertions
            assert response.status_code == 500
            data = response.json()
            assert "error" in data
            assert "Database error" in data["error"]
    
    def test_get_discovery_session_success(self, client):
        """Test successful discovery session retrieval"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_session = {
                "session": {
                    "id": 1,
                    "icp_profile_id": 1,
                    "search_parameters": {"max_leads": 100},
                    "leads_found": 50,
                    "leads_validated": 35,
                    "created_at": "2024-01-01T00:00:00Z"
                },
                "leads": [
                    {
                        "id": 1,
                        "company_name": "TechCorp",
                        "source": "web",
                        "validation_score": 0.9,
                        "is_validated": True
                    }
                ],
                "metrics": {
                    "total_leads": 50,
                    "validated_leads": 35,
                    "validation_rate": 0.7
                }
            }
            mock_orchestrator.get_discovery_session.return_value = mock_session
            
            # Execute
            response = client.get("/leads/sessions/1")
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert data["session"]["id"] == 1
            assert len(data["leads"]) == 1
            assert data["metrics"]["total_leads"] == 50
            
            mock_orchestrator.get_discovery_session.assert_called_once_with(1)
    
    def test_get_discovery_session_not_found(self, client):
        """Test discovery session retrieval when session not found"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_orchestrator.get_discovery_session.return_value = None
            
            # Execute
            response = client.get("/leads/sessions/999")
            
            # Assertions
            assert response.status_code == 404
            data = response.json()
            assert "error" in data
            assert "Session not found" in data["error"]
    
    def test_get_discovery_session_leads_success(self, client):
        """Test successful discovery session leads retrieval"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_leads = [
                {
                    "id": 1,
                    "company_name": "TechCorp",
                    "source": "web",
                    "validation_score": 0.9,
                    "is_validated": True
                },
                {
                    "id": 2,
                    "company_name": "DataFlow",
                    "source": "social",
                    "validation_score": 0.8,
                    "is_validated": True
                }
            ]
            mock_orchestrator.get_discovery_session_leads.return_value = mock_leads
            
            # Execute
            response = client.get("/leads/sessions/1/leads")
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["company_name"] == "TechCorp"
            assert data[1]["company_name"] == "DataFlow"
            
            mock_orchestrator.get_discovery_session_leads.assert_called_once_with(1)
    
    def test_get_discovery_session_metrics_success(self, client):
        """Test successful discovery session metrics retrieval"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_metrics = {
                "total_leads": 50,
                "validated_leads": 35,
                "validation_rate": 0.7,
                "average_score": 0.8,
                "high_quality_leads": 20,
                "medium_quality_leads": 15,
                "low_quality_leads": 15
            }
            mock_orchestrator.get_discovery_session_metrics.return_value = mock_metrics
            
            # Execute
            response = client.get("/leads/sessions/1/metrics")
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert data["total_leads"] == 50
            assert data["validated_leads"] == 35
            assert data["validation_rate"] == 0.7
            
            mock_orchestrator.get_discovery_session_metrics.assert_called_once_with(1)
    
    def test_get_data_sources_success(self, client):
        """Test successful data sources retrieval"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_sources = [
                {
                    "id": 1,
                    "name": "web_search",
                    "type": "web",
                    "is_active": True,
                    "last_used": "2024-01-01T00:00:00Z"
                },
                {
                    "id": 2,
                    "name": "linkedin",
                    "type": "social",
                    "is_active": True,
                    "last_used": "2024-01-01T00:00:00Z"
                }
            ]
            mock_orchestrator.get_data_sources.return_value = mock_sources
            
            # Execute
            response = client.get("/leads/data-sources")
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["name"] == "web_search"
            assert data[1]["name"] == "linkedin"
            
            mock_orchestrator.get_data_sources.assert_called_once()
    
    def test_create_data_source_success(self, client):
        """Test successful data source creation"""
        with patch('api.ai_endpoints.orchestrator') as mock_orchestrator:
            # Setup mock orchestrator
            mock_source = {
                "id": 3,
                "name": "twitter",
                "type": "social",
                "is_active": True,
                "last_used": None
            }
            mock_orchestrator.create_data_source.return_value = mock_source
            
            # Execute
            response = client.post(
                "/leads/data-sources",
                json={
                    "name": "twitter",
                    "type": "social",
                    "is_active": True
                }
            )
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "twitter"
            assert data["type"] == "social"
            assert data["is_active"] is True
            
            mock_orchestrator.create_data_source.assert_called_once()
    
    def test_create_data_source_invalid_input(self, client):
        """Test data source creation with invalid input"""
        # Execute with invalid input
        response = client.post(
            "/leads/data-sources",
            json={
                "name": "",  # Empty name
                "type": "invalid",  # Invalid type
                "is_active": "not_boolean"  # Invalid boolean
            }
        )
        
        # Assertions
        assert response.status_code == 422  # Validation error

if __name__ == "__main__":
    pytest.main([__file__])
