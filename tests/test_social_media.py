"""
Test Social Media Integration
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

from integrations.social_media import SocialMediaScraper

class TestSocialMediaScraper:
    """Test cases for SocialMediaScraper"""
    
    @pytest.fixture
    def scraper(self):
        """Create a SocialMediaScraper instance for testing"""
        return SocialMediaScraper()
    
    @pytest.fixture
    def sample_company_name(self):
        """Sample company name for testing"""
        return "TechCorp"
    
    @pytest.fixture
    def sample_linkedin_html(self):
        """Sample LinkedIn HTML content for testing"""
        return """
        <html>
            <head>
                <title>TechCorp | LinkedIn</title>
                <meta name="description" content="TechCorp is a technology company in San Francisco">
            </head>
            <body>
                <h1>TechCorp</h1>
                <p>Technology • 100-500 employees • San Francisco, CA</p>
                <p>Leading technology solutions provider</p>
                <p>Website: https://techcorp.com</p>
                <p>Industry: Technology</p>
                <p>Company size: 100-500 employees</p>
                <p>Headquarters: San Francisco, CA</p>
            </body>
        </html>
        """
    
    @pytest.fixture
    def sample_twitter_html(self):
        """Sample Twitter HTML content for testing"""
        return """
        <html>
            <head>
                <title>TechCorp (@techcorp) / Twitter</title>
                <meta name="description" content="TechCorp - Technology solutions for modern businesses">
            </head>
            <body>
                <h1>TechCorp</h1>
                <p>@techcorp</p>
                <p>Technology solutions for modern businesses</p>
                <p>San Francisco, CA</p>
                <p>https://techcorp.com</p>
            </body>
        </html>
        """
    
    @pytest.fixture
    def sample_facebook_html(self):
        """Sample Facebook HTML content for testing"""
        return """
        <html>
            <head>
                <title>TechCorp | Facebook</title>
                <meta name="description" content="TechCorp - Technology company in San Francisco">
            </head>
            <body>
                <h1>TechCorp</h1>
                <p>Technology company in San Francisco</p>
                <p>Website: https://techcorp.com</p>
                <p>Location: San Francisco, CA</p>
            </body>
        </html>
        """
    
    @pytest.mark.asyncio
    async def test_scrape_linkedin_profile_success(self, scraper, sample_company_name, sample_linkedin_html):
        """Test successful LinkedIn profile scraping"""
        with patch.object(scraper, '_make_request') as mock_request, \
             patch.object(scraper, '_parse_linkedin_profile') as mock_parse:
            
            # Setup mocks
            mock_request.return_value = sample_linkedin_html
            mock_parse.return_value = {
                "company_name": "TechCorp",
                "industry": "technology",
                "company_size": "100-500 employees",
                "location": "San Francisco, CA",
                "website": "https://techcorp.com",
                "description": "Leading technology solutions provider",
                "source": "linkedin"
            }
            
            # Execute
            result = await scraper.scrape_linkedin_profile(sample_company_name)
            
            # Assertions
            assert result is not None
            assert "company_name" in result
            assert "industry" in result
            assert "company_size" in result
            assert "location" in result
            assert "website" in result
            assert "description" in result
            assert "source" in result
            assert result["source"] == "linkedin"
            
            mock_request.assert_called_once()
            mock_parse.assert_called_once_with(sample_linkedin_html)
    
    @pytest.mark.asyncio
    async def test_scrape_linkedin_profile_failure(self, scraper, sample_company_name):
        """Test LinkedIn profile scraping failure handling"""
        with patch.object(scraper, '_make_request') as mock_request:
            # Mock request failure
            mock_request.side_effect = Exception("Network error")
            
            # Execute
            result = await scraper.scrape_linkedin_profile(sample_company_name)
            
            # Assertions
            assert result == {}
    
    @pytest.mark.asyncio
    async def test_scrape_twitter_profile_success(self, scraper, sample_company_name, sample_twitter_html):
        """Test successful Twitter profile scraping"""
        with patch.object(scraper, '_make_request') as mock_request, \
             patch.object(scraper, '_parse_twitter_profile') as mock_parse:
            
            # Setup mocks
            mock_request.return_value = sample_twitter_html
            mock_parse.return_value = {
                "company_name": "TechCorp",
                "handle": "@techcorp",
                "description": "Technology solutions for modern businesses",
                "location": "San Francisco, CA",
                "website": "https://techcorp.com",
                "source": "twitter"
            }
            
            # Execute
            result = await scraper.scrape_twitter_profile(sample_company_name)
            
            # Assertions
            assert result is not None
            assert "company_name" in result
            assert "handle" in result
            assert "description" in result
            assert "location" in result
            assert "website" in result
            assert "source" in result
            assert result["source"] == "twitter"
            
            mock_request.assert_called_once()
            mock_parse.assert_called_once_with(sample_twitter_html)
    
    @pytest.mark.asyncio
    async def test_scrape_twitter_profile_failure(self, scraper, sample_company_name):
        """Test Twitter profile scraping failure handling"""
        with patch.object(scraper, '_make_request') as mock_request:
            # Mock request failure
            mock_request.side_effect = Exception("Network error")
            
            # Execute
            result = await scraper.scrape_twitter_profile(sample_company_name)
            
            # Assertions
            assert result == {}
    
    @pytest.mark.asyncio
    async def test_scrape_facebook_profile_success(self, scraper, sample_company_name, sample_facebook_html):
        """Test successful Facebook profile scraping"""
        with patch.object(scraper, '_make_request') as mock_request, \
             patch.object(scraper, '_parse_facebook_profile') as mock_parse:
            
            # Setup mocks
            mock_request.return_value = sample_facebook_html
            mock_parse.return_value = {
                "company_name": "TechCorp",
                "description": "Technology company in San Francisco",
                "website": "https://techcorp.com",
                "location": "San Francisco, CA",
                "source": "facebook"
            }
            
            # Execute
            result = await scraper.scrape_facebook_profile(sample_company_name)
            
            # Assertions
            assert result is not None
            assert "company_name" in result
            assert "description" in result
            assert "website" in result
            assert "location" in result
            assert "source" in result
            assert result["source"] == "facebook"
            
            mock_request.assert_called_once()
            mock_parse.assert_called_once_with(sample_facebook_html)
    
    @pytest.mark.asyncio
    async def test_scrape_facebook_profile_failure(self, scraper, sample_company_name):
        """Test Facebook profile scraping failure handling"""
        with patch.object(scraper, '_make_request') as mock_request:
            # Mock request failure
            mock_request.side_effect = Exception("Network error")
            
            # Execute
            result = await scraper.scrape_facebook_profile(sample_company_name)
            
            # Assertions
            assert result == {}
    
    def test_parse_linkedin_profile(self, scraper, sample_linkedin_html):
        """Test LinkedIn profile parsing"""
        # Mock BeautifulSoup parsing
        with patch('integrations.social_media.BeautifulSoup') as mock_soup:
            # Setup mock soup object
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock title element
            mock_title = Mock()
            mock_title.text = "TechCorp | LinkedIn"
            mock_soup_instance.find.return_value = mock_title
            
            # Mock meta description
            mock_meta = Mock()
            mock_meta.get.return_value = "TechCorp is a technology company in San Francisco"
            mock_soup_instance.find_all.return_value = [mock_meta]
            
            # Execute
            result = scraper._parse_linkedin_profile(sample_linkedin_html)
            
            # Assertions
            assert "company_name" in result
            assert "description" in result
            assert "source" in result
            assert result["source"] == "linkedin"
    
    def test_parse_twitter_profile(self, scraper, sample_twitter_html):
        """Test Twitter profile parsing"""
        # Mock BeautifulSoup parsing
        with patch('integrations.social_media.BeautifulSoup') as mock_soup:
            # Setup mock soup object
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock title element
            mock_title = Mock()
            mock_title.text = "TechCorp (@techcorp) / Twitter"
            mock_soup_instance.find.return_value = mock_title
            
            # Mock meta description
            mock_meta = Mock()
            mock_meta.get.return_value = "TechCorp - Technology solutions for modern businesses"
            mock_soup_instance.find_all.return_value = [mock_meta]
            
            # Execute
            result = scraper._parse_twitter_profile(sample_twitter_html)
            
            # Assertions
            assert "company_name" in result
            assert "description" in result
            assert "source" in result
            assert result["source"] == "twitter"
    
    def test_parse_facebook_profile(self, scraper, sample_facebook_html):
        """Test Facebook profile parsing"""
        # Mock BeautifulSoup parsing
        with patch('integrations.social_media.BeautifulSoup') as mock_soup:
            # Setup mock soup object
            mock_soup_instance = Mock()
            mock_soup.return_value = mock_soup_instance
            
            # Mock title element
            mock_title = Mock()
            mock_title.text = "TechCorp | Facebook"
            mock_soup_instance.find.return_value = mock_title
            
            # Mock meta description
            mock_meta = Mock()
            mock_meta.get.return_value = "TechCorp - Technology company in San Francisco"
            mock_soup_instance.find_all.return_value = [mock_meta]
            
            # Execute
            result = scraper._parse_facebook_profile(sample_facebook_html)
            
            # Assertions
            assert "company_name" in result
            assert "description" in result
            assert "source" in result
            assert result["source"] == "facebook"
    
    def test_build_linkedin_url(self, scraper, sample_company_name):
        """Test LinkedIn URL building"""
        result = scraper._build_linkedin_url(sample_company_name)
        
        # Assertions
        assert "linkedin.com" in result
        assert "company" in result
        assert "TechCorp" in result
    
    def test_build_twitter_url(self, scraper, sample_company_name):
        """Test Twitter URL building"""
        result = scraper._build_twitter_url(sample_company_name)
        
        # Assertions
        assert "twitter.com" in result
        assert "TechCorp" in result
    
    def test_build_facebook_url(self, scraper, sample_company_name):
        """Test Facebook URL building"""
        result = scraper._build_facebook_url(sample_company_name)
        
        # Assertions
        assert "facebook.com" in result
        assert "TechCorp" in result
    
    def test_extract_company_info_from_text(self, scraper):
        """Test company information extraction from text"""
        text = "TechCorp - Technology company • 100-500 employees • San Francisco, CA • https://techcorp.com"
        
        result = scraper._extract_company_info_from_text(text)
        
        # Assertions
        assert "company_name" in result
        assert "industry" in result
        assert "company_size" in result
        assert "location" in result
        assert "website" in result
    
    def test_extract_company_size_from_text(self, scraper):
        """Test company size extraction from text"""
        test_cases = [
            ("100-500 employees", "100-500 employees"),
            ("50-200 employees", "50-200 employees"),
            ("500-1000 employees", "500-1000 employees"),
            ("1000+ employees", "1000+ employees"),
            ("No size info", "Unknown")
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_company_size_from_text(text)
            assert result == expected
    
    def test_extract_industry_from_text(self, scraper):
        """Test industry extraction from text"""
        test_cases = [
            ("Technology company", "technology"),
            ("SaaS provider", "technology"),
            ("Software development", "technology"),
            ("Retail company", "retail"),
            ("Manufacturing", "manufacturing"),
            ("No industry info", "unknown")
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_industry_from_text(text)
            assert result == expected
    
    def test_extract_location_from_text(self, scraper):
        """Test location extraction from text"""
        test_cases = [
            ("San Francisco, CA", "San Francisco, CA"),
            ("New York, NY", "New York, NY"),
            ("Austin, Texas", "Austin, Texas"),
            ("Remote company", "Remote"),
            ("No location info", "Unknown")
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_location_from_text(text)
            assert result == expected
    
    def test_extract_website_from_text(self, scraper):
        """Test website extraction from text"""
        test_cases = [
            ("https://techcorp.com", "https://techcorp.com"),
            ("http://example.com", "http://example.com"),
            ("www.company.com", "www.company.com"),
            ("No website info", "Unknown")
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_website_from_text(text)
            assert result == expected
    
    def test_clean_company_name(self, scraper):
        """Test company name cleaning"""
        test_cases = [
            ("TechCorp | LinkedIn", "TechCorp"),
            ("TechCorp (@techcorp) / Twitter", "TechCorp"),
            ("TechCorp | Facebook", "TechCorp"),
            ("  TechCorp  ", "TechCorp"),
            ("TechCorp - Technology Solutions", "TechCorp")
        ]
        
        for input_name, expected in test_cases:
            result = scraper._clean_company_name(input_name)
            assert result == expected
    
    def test_is_valid_social_media_url(self, scraper):
        """Test social media URL validation"""
        # Test valid URLs
        valid_urls = [
            "https://linkedin.com/company/techcorp",
            "https://twitter.com/techcorp",
            "https://facebook.com/techcorp",
            "https://www.linkedin.com/company/techcorp",
            "https://www.twitter.com/techcorp",
            "https://www.facebook.com/techcorp"
        ]
        
        for url in valid_urls:
            assert scraper._is_valid_social_media_url(url) is True
        
        # Test invalid URLs
        invalid_urls = [
            "https://example.com",
            "https://youtube.com/techcorp",
            "https://instagram.com/techcorp",
            "not-a-url",
            ""
        ]
        
        for url in invalid_urls:
            assert scraper._is_valid_social_media_url(url) is False
    
    def test_extract_social_media_handle(self, scraper):
        """Test social media handle extraction"""
        test_cases = [
            ("@techcorp", "@techcorp"),
            ("techcorp", "techcorp"),
            ("TechCorp (@techcorp)", "@techcorp"),
            ("No handle", "Unknown")
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_social_media_handle(text)
            assert result == expected
    
    @pytest.mark.asyncio
    async def test_make_request_success(self, scraper, sample_company_name):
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
            result = await scraper._make_request(f"https://linkedin.com/company/{sample_company_name}")
            
            # Assertions
            assert result == "<html>Test content</html>"
            mock_get.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_make_request_failure(self, scraper, sample_company_name):
        """Test HTTP request failure handling"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock request failure
            mock_get.side_effect = Exception("Network error")
            
            # Execute
            result = await scraper._make_request(f"https://linkedin.com/company/{sample_company_name}")
            
            # Assertions
            assert result == ""

if __name__ == "__main__":
    pytest.main([__file__])
