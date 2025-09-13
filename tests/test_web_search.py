"""
Test Web Search Integration
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import aiohttp
from bs4 import BeautifulSoup

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from integrations.web_search import WebSearchEngine

class TestWebSearchEngine:
    """Test cases for WebSearchEngine"""
    
    @pytest.fixture
    def engine(self):
        """Create a WebSearchEngine instance for testing"""
        return WebSearchEngine()
    
    @pytest.fixture
    def sample_query(self):
        """Sample search query for testing"""
        return "mid-size technology companies San Francisco"
    
    @pytest.fixture
    def sample_url(self):
        """Sample URL for testing"""
        return "https://example.com/company"
    
    @pytest.fixture
    def sample_html_content(self):
        """Sample HTML content for testing"""
        return """
        <html>
            <head>
                <title>TechCorp - Technology Solutions</title>
                <meta name="description" content="Leading technology company in San Francisco">
            </head>
            <body>
                <h1>TechCorp</h1>
                <p>We are a mid-size technology company based in San Francisco.</p>
                <p>Industry: Technology</p>
                <p>Company Size: 100-500 employees</p>
                <p>Location: San Francisco, CA</p>
                <p>Website: https://techcorp.com</p>
            </body>
        </html>
        """
    
    @pytest.mark.asyncio
    async def test_search_duckduckgo_success(self, engine, sample_query):
        """Test successful DuckDuckGo search"""
        with patch.object(engine, '_make_request') as mock_request, \
             patch.object(engine, '_parse_duckduckgo_results') as mock_parse:
            
            # Setup mocks
            mock_html = "<html>DuckDuckGo search results</html>"
            mock_request.return_value = mock_html
            
            mock_parse.return_value = [
                {
                    "title": "TechCorp - Technology Solutions",
                    "url": "https://techcorp.com",
                    "snippet": "Leading technology company in San Francisco",
                    "source": "duckduckgo"
                },
                {
                    "title": "DataFlow - Data Analytics",
                    "url": "https://dataflow.com",
                    "snippet": "Mid-size data analytics company",
                    "source": "duckduckgo"
                }
            ]
            
            # Execute
            result = await engine.search_duckduckgo(sample_query)
            
            # Assertions
            assert len(result) == 2
            assert all("title" in item for item in result)
            assert all("url" in item for item in result)
            assert all("snippet" in item for item in result)
            assert all("source" in item for item in result)
            assert all(item["source"] == "duckduckgo" for item in result)
            
            mock_request.assert_called_once()
            mock_parse.assert_called_once_with(mock_html)
    
    @pytest.mark.asyncio
    async def test_search_duckduckgo_failure(self, engine, sample_query):
        """Test DuckDuckGo search failure handling"""
        with patch.object(engine, '_make_request') as mock_request:
            # Mock request failure
            mock_request.side_effect = Exception("Network error")
            
            # Execute
            result = await engine.search_duckduckgo(sample_query)
            
            # Assertions
            assert result == []
    
    @pytest.mark.asyncio
    async def test_scrape_search_results_success(self, engine, sample_url, sample_html_content):
        """Test successful search result scraping"""
        with patch.object(engine, '_make_request') as mock_request, \
             patch.object(engine, '_extract_company_info') as mock_extract:
            
            # Setup mocks
            mock_request.return_value = sample_html_content
            
            mock_extract.return_value = {
                "company_name": "TechCorp",
                "industry": "technology",
                "company_size": "mid-size",
                "location": "San Francisco, CA",
                "website": "https://techcorp.com",
                "description": "Leading technology company in San Francisco"
            }
            
            # Execute
            result = await engine.scrape_search_results(sample_url)
            
            # Assertions
            assert result is not None
            assert "company_name" in result
            assert "industry" in result
            assert "company_size" in result
            assert "location" in result
            assert "website" in result
            assert "description" in result
            
            mock_request.assert_called_once_with(sample_url)
            mock_extract.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_scrape_search_results_failure(self, engine, sample_url):
        """Test search result scraping failure handling"""
        with patch.object(engine, '_make_request') as mock_request:
            # Mock request failure
            mock_request.side_effect = Exception("Network error")
            
            # Execute
            result = await engine.scrape_search_results(sample_url)
            
            # Assertions
            assert result == {}
    
    def test_parse_duckduckgo_results(self, engine, sample_html_content):
        """Test DuckDuckGo results parsing"""
        # Mock BeautifulSoup parsing
        with patch('integrations.web_search.BeautifulSoup') as mock_soup:
            # Setup mock soup object
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock search result elements
            mock_result1 = Mock()
            mock_result1.find.return_value = Mock(text="TechCorp - Technology Solutions")
            mock_result1.get.return_value = "https://techcorp.com"
            mock_result1.find_all.return_value = [Mock(text="Leading technology company in San Francisco")]
            
            mock_result2 = Mock()
            mock_result2.find.return_value = Mock(text="DataFlow - Data Analytics")
            mock_result2.get.return_value = "https://dataflow.com"
            mock_result2.find_all.return_value = [Mock(text="Mid-size data analytics company")]
            
            mock_soup_instance.find_all.return_value = [mock_result1, mock_result2]
            
            # Execute
            result = engine._parse_duckduckgo_results(sample_html_content)
            
            # Assertions
            assert len(result) == 2
            assert all("title" in item for item in result)
            assert all("url" in item for item in result)
            assert all("snippet" in item for item in result)
            assert all("source" in item for item in result)
            assert all(item["source"] == "duckduckgo" for item in result)
    
    def test_extract_company_info(self, engine, sample_html_content):
        """Test company information extraction"""
        # Mock BeautifulSoup parsing
        with patch('integrations.web_search.BeautifulSoup') as mock_soup:
            # Setup mock soup object
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock title and meta elements
            mock_title = Mock()
            mock_title.text = "TechCorp - Technology Solutions"
            mock_soup_instance.find.return_value = mock_title
            
            # Mock meta description
            mock_meta = Mock()
            mock_meta.get.return_value = "Leading technology company in San Francisco"
            mock_soup_instance.find_all.return_value = [mock_meta]
            
            # Execute
            result = engine._extract_company_info(sample_html_content)
            
            # Assertions
            assert "company_name" in result
            assert "description" in result
            assert result["company_name"] == "TechCorp - Technology Solutions"
            assert result["description"] == "Leading technology company in San Francisco"
    
    def test_extract_company_info_fallback(self, engine):
        """Test company information extraction with fallback"""
        # Mock BeautifulSoup parsing with minimal content
        with patch('integrations.web_search.BeautifulSoup') as mock_soup:
            # Setup mock soup object with minimal content
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock title element
            mock_title = Mock()
            mock_title.text = "Company Page"
            mock_soup_instance.find.return_value = mock_title
            
            # Mock meta description
            mock_meta = Mock()
            mock_meta.get.return_value = "Company description"
            mock_soup_instance.find_all.return_value = [mock_meta]
            
            # Execute
            result = engine._extract_company_info("<html><body>Minimal content</body></html>")
            
            # Assertions
            assert "company_name" in result
            assert "description" in result
            assert result["company_name"] == "Company Page"
            assert result["description"] == "Company description"
    
    @pytest.mark.asyncio
    async def test_make_request_success(self, engine, sample_url):
        """Test successful HTTP request"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Setup mock response
            mock_response = Mock()
            mock_response.status = 200
            mock_response.text.return_value = "<html>Test content</html>"
            mock_response.__aenter__.return_value = mock_response
            mock_response.__aexit__.return_value = None
            
            mock_get.return_value = mock_response
            
            # Execute
            result = await engine._make_request(sample_url)
            
            # Assertions
            assert result == "<html>Test content</html>"
            mock_get.assert_called_once_with(sample_url, headers=engine.headers)
    
    @pytest.mark.asyncio
    async def test_make_request_failure(self, engine, sample_url):
        """Test HTTP request failure handling"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock request failure
            mock_get.side_effect = Exception("Network error")
            
            # Execute
            result = await engine._make_request(sample_url)
            
            # Assertions
            assert result == ""
    
    def test_build_duckduckgo_url(self, engine, sample_query):
        """Test DuckDuckGo URL building"""
        result = engine._build_duckduckgo_url(sample_query)
        
        # Assertions
        assert "duckduckgo.com" in result
        assert "q=" in result
        assert "mid-size" in result
        assert "technology" in result
        assert "companies" in result
        assert "San" in result
        assert "Francisco" in result
    
    def test_clean_text(self, engine):
        """Test text cleaning functionality"""
        dirty_text = "  TechCorp\n\n  \t  - Technology Solutions  \n  "
        result = engine._clean_text(dirty_text)
        
        # Assertions
        assert result == "TechCorp - Technology Solutions"
        assert "  " not in result
        assert "\n" not in result
        assert "\t" not in result
    
    def test_extract_company_size(self, engine):
        """Test company size extraction"""
        # Test various company size indicators
        test_cases = [
            ("100-500 employees", "mid-size"),
            ("50-200 employees", "small"),
            ("500-1000 employees", "large"),
            ("1000+ employees", "enterprise"),
            ("No size info", "unknown")
        ]
        
        for text, expected in test_cases:
            result = engine._extract_company_size(text)
            assert result == expected
    
    def test_extract_industry(self, engine):
        """Test industry extraction"""
        # Test various industry indicators
        test_cases = [
            ("Technology company", "technology"),
            ("SaaS provider", "technology"),
            ("Software development", "technology"),
            ("Retail company", "retail"),
            ("Manufacturing", "manufacturing"),
            ("No industry info", "unknown")
        ]
        
        for text, expected in test_cases:
            result = engine._extract_industry(text)
            assert result == expected
    
    def test_extract_location(self, engine):
        """Test location extraction"""
        # Test various location indicators
        test_cases = [
            ("San Francisco, CA", "San Francisco, CA"),
            ("New York, NY", "New York, NY"),
            ("Austin, Texas", "Austin, Texas"),
            ("Remote company", "Remote"),
            ("No location info", "Unknown")
        ]
        
        for text, expected in test_cases:
            result = engine._extract_location(text)
            assert result == expected
    
    def test_is_valid_url(self, engine):
        """Test URL validation"""
        # Test valid URLs
        valid_urls = [
            "https://techcorp.com",
            "http://example.com",
            "https://www.company.com/page",
            "https://subdomain.example.com"
        ]
        
        for url in valid_urls:
            assert engine._is_valid_url(url) is True
        
        # Test invalid URLs
        invalid_urls = [
            "not-a-url",
            "ftp://example.com",
            "javascript:alert('test')",
            "mailto:test@example.com",
            ""
        ]
        
        for url in invalid_urls:
            assert engine._is_valid_url(url) is False
    
    def test_extract_domain(self, engine):
        """Test domain extraction"""
        test_cases = [
            ("https://techcorp.com", "techcorp.com"),
            ("http://www.example.com/page", "www.example.com"),
            ("https://subdomain.company.com/path", "subdomain.company.com"),
            ("invalid-url", "invalid-url")
        ]
        
        for url, expected in test_cases:
            result = engine._extract_domain(url)
            assert result == expected

if __name__ == "__main__":
    pytest.main([__file__])
