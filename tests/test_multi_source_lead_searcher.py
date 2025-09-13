"""
Test Multi-Source Lead Searcher
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import json

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from integrations.gpt5_lead_searcher import MultiSourceLeadSearcher
from data.ai_schemas import ICPProfile, LeadSearchParameters

class TestMultiSourceLeadSearcher:
    """Test cases for MultiSourceLeadSearcher"""
    
    @pytest.fixture
    def searcher(self):
        """Create a MultiSourceLeadSearcher instance for testing"""
        return MultiSourceLeadSearcher()
    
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
    def sample_prompts(self):
        """Sample search prompts for testing"""
        return {
            "web": ["Find mid-size tech companies", "Search for SaaS companies"],
            "social": ["Find CTOs on LinkedIn", "Search for VP Engineering"],
            "industry": ["Search tech industry databases"]
        }
    
    @pytest.mark.asyncio
    async def test_search_leads_success(self, searcher, sample_icp_profile, sample_search_parameters, sample_prompts):
        """Test successful lead search across multiple sources"""
        with patch.object(searcher, '_search_web_sources') as mock_web, \
             patch.object(searcher, '_search_social_sources') as mock_social, \
             patch.object(searcher, '_search_industry_sources') as mock_industry, \
             patch.object(searcher, '_deduplicate_leads') as mock_dedup, \
             patch.object(searcher, '_rank_leads') as mock_rank:
            
            # Setup mocks
            mock_web.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com"},
                {"company_name": "TechCorp", "source": "web", "website": "techcorp.com"}
            ]
            mock_social.return_value = [
                {"company_name": "SocialCorp", "source": "social", "linkedin": "linkedin.com/socialcorp"}
            ]
            mock_industry.return_value = [
                {"company_name": "IndustryCorp", "source": "industry", "database": "tech_db"}
            ]
            
            mock_dedup.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com"},
                {"company_name": "TechCorp", "source": "web", "website": "techcorp.com"},
                {"company_name": "SocialCorp", "source": "social", "linkedin": "linkedin.com/socialcorp"},
                {"company_name": "IndustryCorp", "source": "industry", "database": "tech_db"}
            ]
            
            mock_rank.return_value = [
                {"company_name": "TechCorp", "source": "web", "website": "techcorp.com", "relevance_score": 0.9},
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com", "relevance_score": 0.8},
                {"company_name": "SocialCorp", "source": "social", "linkedin": "linkedin.com/socialcorp", "relevance_score": 0.7},
                {"company_name": "IndustryCorp", "source": "industry", "database": "tech_db", "relevance_score": 0.6}
            ]
            
            # Execute
            result = await searcher.search_leads(sample_icp_profile, sample_search_parameters, sample_prompts)
            
            # Assertions
            assert len(result) == 4
            assert all(lead["source"] in ["web", "social", "industry"] for lead in result)
            assert all("relevance_score" in lead for lead in result)
            
            # Verify method calls
            mock_web.assert_called_once()
            mock_social.assert_called_once()
            mock_industry.assert_called_once()
            mock_dedup.assert_called_once()
            mock_rank.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_leads_with_limited_sources(self, searcher, sample_icp_profile, sample_prompts):
        """Test lead search with limited sources"""
        search_parameters = {
            "max_leads": 50,
            "search_depth": "shallow",
            "sources": ["web"],  # Only web search
            "validation_threshold": 0.7
        }
        
        with patch.object(searcher, '_search_web_sources') as mock_web, \
             patch.object(searcher, '_search_social_sources') as mock_social, \
             patch.object(searcher, '_search_industry_sources') as mock_industry, \
             patch.object(searcher, '_deduplicate_leads') as mock_dedup, \
             patch.object(searcher, '_rank_leads') as mock_rank:
            
            # Setup mocks
            mock_web.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com"}
            ]
            mock_dedup.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com"}
            ]
            mock_rank.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com", "relevance_score": 0.8}
            ]
            
            # Execute
            result = await searcher.search_leads(sample_icp_profile, search_parameters, sample_prompts)
            
            # Assertions
            assert len(result) == 1
            assert result[0]["source"] == "web"
            
            # Verify only web search was called
            mock_web.assert_called_once()
            mock_social.assert_not_called()
            mock_industry.assert_not_called()
            mock_dedup.assert_called_once()
            mock_rank.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_web_sources(self, searcher, sample_icp_profile, sample_prompts):
        """Test web source search functionality"""
        with patch.object(searcher, '_call_gpt5_model') as mock_call_model, \
             patch.object(searcher, '_parse_web_search_results') as mock_parse:
            
            # Setup mocks
            mock_response = json.dumps({
                "leads": [
                    {"company_name": "WebCorp", "website": "webcorp.com", "industry": "technology"},
                    {"company_name": "TechCorp", "website": "techcorp.com", "industry": "technology"}
                ]
            })
            mock_call_model.return_value = mock_response
            
            mock_parse.return_value = [
                {"company_name": "WebCorp", "source": "web", "website": "webcorp.com"},
                {"company_name": "TechCorp", "source": "web", "website": "techcorp.com"}
            ]
            
            # Execute
            result = await searcher._search_web_sources(sample_icp_profile, sample_prompts["web"])
            
            # Assertions
            assert len(result) == 2
            assert all(lead["source"] == "web" for lead in result)
            assert all("company_name" in lead for lead in result)
            
            mock_call_model.assert_called_once()
            mock_parse.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_social_sources(self, searcher, sample_icp_profile, sample_prompts):
        """Test social source search functionality"""
        with patch.object(searcher, '_call_gpt5_model') as mock_call_model, \
             patch.object(searcher, '_parse_social_search_results') as mock_parse:
            
            # Setup mocks
            mock_response = json.dumps({
                "leads": [
                    {"company_name": "SocialCorp", "linkedin": "linkedin.com/socialcorp", "industry": "technology"},
                    {"company_name": "LinkedInCorp", "linkedin": "linkedin.com/linkedincorp", "industry": "technology"}
                ]
            })
            mock_call_model.return_value = mock_response
            
            mock_parse.return_value = [
                {"company_name": "SocialCorp", "source": "social", "linkedin": "linkedin.com/socialcorp"},
                {"company_name": "LinkedInCorp", "source": "social", "linkedin": "linkedin.com/linkedincorp"}
            ]
            
            # Execute
            result = await searcher._search_social_sources(sample_icp_profile, sample_prompts["social"])
            
            # Assertions
            assert len(result) == 2
            assert all(lead["source"] == "social" for lead in result)
            assert all("company_name" in lead for lead in result)
            
            mock_call_model.assert_called_once()
            mock_parse.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_industry_sources(self, searcher, sample_icp_profile, sample_prompts):
        """Test industry source search functionality"""
        with patch.object(searcher, '_call_gpt5_model') as mock_call_model, \
             patch.object(searcher, '_parse_industry_search_results') as mock_parse:
            
            # Setup mocks
            mock_response = json.dumps({
                "leads": [
                    {"company_name": "IndustryCorp", "database": "tech_db", "industry": "technology"},
                    {"company_name": "DatabaseCorp", "database": "industry_db", "industry": "technology"}
                ]
            })
            mock_call_model.return_value = mock_response
            
            mock_parse.return_value = [
                {"company_name": "IndustryCorp", "source": "industry", "database": "tech_db"},
                {"company_name": "DatabaseCorp", "source": "industry", "database": "industry_db"}
            ]
            
            # Execute
            result = await searcher._search_industry_sources(sample_icp_profile, sample_prompts["industry"])
            
            # Assertions
            assert len(result) == 2
            assert all(lead["source"] == "industry" for lead in result)
            assert all("company_name" in lead for lead in result)
            
            mock_call_model.assert_called_once()
            mock_parse.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_call_gpt5_model(self, searcher, sample_icp_profile, sample_prompts):
        """Test GPT-5 model calling functionality"""
        with patch.object(searcher.openai_client.chat.completions, 'create') as mock_create:
            # Setup mock response
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "leads": [{"company_name": "TestCorp", "industry": "technology"}]
            })
            mock_create.return_value = mock_response
            
            # Execute
            result = await searcher._call_gpt5_model(sample_icp_profile, sample_prompts["web"])
            
            # Assertions
            assert result is not None
            assert "leads" in json.loads(result)
            
            mock_create.assert_called_once()
    
    def test_deduplicate_leads(self, searcher):
        """Test lead deduplication functionality"""
        leads = [
            {"company_name": "TechCorp", "website": "techcorp.com", "source": "web"},
            {"company_name": "TechCorp", "website": "techcorp.com", "source": "social"},  # Duplicate
            {"company_name": "DataFlow", "website": "dataflow.com", "source": "web"},
            {"company_name": "TechCorp", "website": "techcorp.io", "source": "industry"},  # Different domain
            {"company_name": "", "website": "empty.com", "source": "web"}  # Empty name
        ]
        
        result = searcher._deduplicate_leads(leads)
        
        # Assertions
        assert len(result) == 3  # Should remove duplicate and empty name
        company_names = [lead["company_name"] for lead in result]
        assert "TechCorp" in company_names
        assert "DataFlow" in company_names
        assert company_names.count("TechCorp") == 1  # No duplicates
    
    def test_rank_leads(self, searcher, sample_icp_profile):
        """Test lead ranking functionality"""
        leads = [
            {"company_name": "TechCorp", "industry": "technology", "company_size": "mid-size"},
            {"company_name": "RetailCorp", "industry": "retail", "company_size": "large"},
            {"company_name": "StartupCorp", "industry": "technology", "company_size": "small"}
        ]
        
        result = searcher._rank_leads(leads, sample_icp_profile)
        
        # Assertions
        assert len(result) == 3
        assert all("relevance_score" in lead for lead in result)
        
        # TechCorp should have highest score (matches industry and size)
        tech_corp = next(lead for lead in result if lead["company_name"] == "TechCorp")
        retail_corp = next(lead for lead in result if lead["company_name"] == "RetailCorp")
        startup_corp = next(lead for lead in result if lead["company_name"] == "StartupCorp")
        
        assert tech_corp["relevance_score"] > retail_corp["relevance_score"]
        assert tech_corp["relevance_score"] > startup_corp["relevance_score"]
    
    def test_parse_web_search_results(self, searcher):
        """Test web search results parsing"""
        response = json.dumps({
            "leads": [
                {"company_name": "WebCorp", "website": "webcorp.com", "industry": "technology"},
                {"company_name": "TechCorp", "website": "techcorp.com", "industry": "technology"}
            ]
        })
        
        result = searcher._parse_web_search_results(response)
        
        # Assertions
        assert len(result) == 2
        assert all(lead["source"] == "web" for lead in result)
        assert all("company_name" in lead for lead in result)
        assert all("website" in lead for lead in result)
    
    def test_parse_social_search_results(self, searcher):
        """Test social search results parsing"""
        response = json.dumps({
            "leads": [
                {"company_name": "SocialCorp", "linkedin": "linkedin.com/socialcorp", "industry": "technology"},
                {"company_name": "LinkedInCorp", "linkedin": "linkedin.com/linkedincorp", "industry": "technology"}
            ]
        })
        
        result = searcher._parse_social_search_results(response)
        
        # Assertions
        assert len(result) == 2
        assert all(lead["source"] == "social" for lead in result)
        assert all("company_name" in lead for lead in result)
        assert all("linkedin" in lead for lead in result)
    
    def test_parse_industry_search_results(self, searcher):
        """Test industry search results parsing"""
        response = json.dumps({
            "leads": [
                {"company_name": "IndustryCorp", "database": "tech_db", "industry": "technology"},
                {"company_name": "DatabaseCorp", "database": "industry_db", "industry": "technology"}
            ]
        })
        
        result = searcher._parse_industry_search_results(response)
        
        # Assertions
        assert len(result) == 2
        assert all(lead["source"] == "industry" for lead in result)
        assert all("company_name" in lead for lead in result)
        assert all("database" in lead for lead in result)
    
    def test_build_search_prompt(self, searcher, sample_icp_profile, sample_prompts):
        """Test search prompt building"""
        result = searcher._build_search_prompt(sample_icp_profile, sample_prompts["web"])
        
        # Assertions
        assert "ICP Profile:" in result
        assert "Search Prompts:" in result
        assert "technology" in result
        assert "mid-size" in result
        assert "San Francisco" in result
        assert "Find mid-size tech companies" in result
        assert "Search for SaaS companies" in result

if __name__ == "__main__":
    pytest.main([__file__])
