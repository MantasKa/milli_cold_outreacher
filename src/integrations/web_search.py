"""
Web Search Integration
Provides web search capabilities for lead discovery
"""
import asyncio
import logging
from typing import Dict, List, Any, Optional
import aiohttp
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
from config import settings

logger = logging.getLogger(__name__)

class WebSearchEngine:
    """
    Web search engine for lead discovery
    """
    
    def __init__(self):
        self.session = None
        self.search_engines = {
            "duckduckgo": "https://html.duckduckgo.com/html/",
            "google": "https://www.google.com/search",
            "bing": "https://www.bing.com/search"
        }
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    async def search_duckduckgo(self, query: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Search DuckDuckGo for leads
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        try:
            logger.info(f"Searching DuckDuckGo for: {query}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Prepare search parameters
            params = {
                "q": query,
                "kl": "us-en",
                "s": "0"
            }
            
            async with self.session.get(
                self.search_engines["duckduckgo"],
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    results = self._parse_duckduckgo_results(html, max_results)
                    logger.info(f"Found {len(results)} results from DuckDuckGo")
                    return results
                else:
                    logger.error(f"DuckDuckGo search failed with status {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching DuckDuckGo: {str(e)}")
            return []
    
    async def search_google(self, query: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Search Google for leads (Note: This is a simplified implementation)
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        try:
            logger.info(f"Searching Google for: {query}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Prepare search parameters
            params = {
                "q": query,
                "num": min(max_results, 20)
            }
            
            async with self.session.get(
                self.search_engines["google"],
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    results = self._parse_google_results(html, max_results)
                    logger.info(f"Found {len(results)} results from Google")
                    return results
                else:
                    logger.error(f"Google search failed with status {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching Google: {str(e)}")
            return []
    
    async def search_bing(self, query: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Search Bing for leads
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        try:
            logger.info(f"Searching Bing for: {query}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Prepare search parameters
            params = {
                "q": query,
                "count": min(max_results, 20)
            }
            
            async with self.session.get(
                self.search_engines["bing"],
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    results = self._parse_bing_results(html, max_results)
                    logger.info(f"Found {len(results)} results from Bing")
                    return results
                else:
                    logger.error(f"Bing search failed with status {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching Bing: {str(e)}")
            return []
    
    async def scrape_search_results(self, url: str) -> Dict[str, Any]:
        """
        Scrape search results from a URL
        
        Args:
            url: URL to scrape
            
        Returns:
            Scraped data
        """
        try:
            logger.info(f"Scraping URL: {url}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            async with self.session.get(
                url,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract company information
                    company_data = self._extract_company_data(soup, url)
                    
                    logger.info(f"Scraped data from {url}")
                    return company_data
                else:
                    logger.error(f"Failed to scrape {url} with status {response.status}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error scraping URL {url}: {str(e)}")
            return {}
    
    def _parse_duckduckgo_results(self, html: str, max_results: int) -> List[Dict[str, Any]]:
        """Parse DuckDuckGo search results"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            # Find result containers
            result_containers = soup.find_all('div', class_='result')
            
            for container in result_containers[:max_results]:
                try:
                    # Extract title and link
                    title_elem = container.find('a', class_='result__a')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    
                    # Extract snippet
                    snippet_elem = container.find('a', class_='result__snippet')
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    
                    # Extract domain
                    domain = urlparse(link).netloc
                    
                    result = {
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "domain": domain,
                        "source": "duckduckgo",
                        "scraped_at": datetime.utcnow().isoformat()
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.error(f"Error parsing DuckDuckGo result: {str(e)}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error parsing DuckDuckGo results: {str(e)}")
            return []
    
    def _parse_google_results(self, html: str, max_results: int) -> List[Dict[str, Any]]:
        """Parse Google search results"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            # Find result containers
            result_containers = soup.find_all('div', class_='g')
            
            for container in result_containers[:max_results]:
                try:
                    # Extract title and link
                    title_elem = container.find('h3')
                    link_elem = container.find('a')
                    
                    if not title_elem or not link_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = link_elem.get('href', '')
                    
                    # Extract snippet
                    snippet_elem = container.find('span', class_='aCOpRe')
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    
                    # Extract domain
                    domain = urlparse(link).netloc
                    
                    result = {
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "domain": domain,
                        "source": "google",
                        "scraped_at": datetime.utcnow().isoformat()
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.error(f"Error parsing Google result: {str(e)}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error parsing Google results: {str(e)}")
            return []
    
    def _parse_bing_results(self, html: str, max_results: int) -> List[Dict[str, Any]]:
        """Parse Bing search results"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            # Find result containers
            result_containers = soup.find_all('li', class_='b_algo')
            
            for container in result_containers[:max_results]:
                try:
                    # Extract title and link
                    title_elem = container.find('h2')
                    link_elem = container.find('a')
                    
                    if not title_elem or not link_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = link_elem.get('href', '')
                    
                    # Extract snippet
                    snippet_elem = container.find('p')
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    
                    # Extract domain
                    domain = urlparse(link).netloc
                    
                    result = {
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "domain": domain,
                        "source": "bing",
                        "scraped_at": datetime.utcnow().isoformat()
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.error(f"Error parsing Bing result: {str(e)}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error parsing Bing results: {str(e)}")
            return []
    
    def _extract_company_data(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract company data from a webpage"""
        try:
            company_data = {
                "url": url,
                "domain": urlparse(url).netloc,
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Extract title
            title = soup.find('title')
            if title:
                company_data["title"] = title.get_text(strip=True)
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                company_data["description"] = meta_desc.get('content', '')
            
            # Extract company name from title or h1
            h1 = soup.find('h1')
            if h1:
                company_data["company_name"] = h1.get_text(strip=True)
            elif title:
                # Try to extract company name from title
                title_text = title.get_text(strip=True)
                company_data["company_name"] = title_text.split(' - ')[0].split(' | ')[0]
            
            # Extract contact information
            contact_info = self._extract_contact_info(soup)
            if contact_info:
                company_data["contact_info"] = contact_info
            
            # Extract social media links
            social_links = self._extract_social_links(soup)
            if social_links:
                company_data["social_links"] = social_links
            
            # Extract industry keywords
            industry_keywords = self._extract_industry_keywords(soup)
            if industry_keywords:
                company_data["industry_keywords"] = industry_keywords
            
            return company_data
            
        except Exception as e:
            logger.error(f"Error extracting company data: {str(e)}")
            return {"url": url, "error": str(e)}
    
    def _extract_contact_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract contact information from webpage"""
        try:
            contact_info = {}
            
            # Look for email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            text = soup.get_text()
            emails = re.findall(email_pattern, text)
            if emails:
                contact_info["emails"] = list(set(emails))
            
            # Look for phone numbers
            phone_pattern = r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
            phones = re.findall(phone_pattern, text)
            if phones:
                contact_info["phones"] = [''.join(phone) for phone in phones]
            
            # Look for address information
            address_elements = soup.find_all(['address', 'div'], class_=re.compile(r'address|location|contact'))
            if address_elements:
                addresses = [elem.get_text(strip=True) for elem in address_elements]
                contact_info["addresses"] = addresses
            
            return contact_info
            
        except Exception as e:
            logger.error(f"Error extracting contact info: {str(e)}")
            return {}
    
    def _extract_social_links(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media links from webpage"""
        try:
            social_links = {}
            
            # Common social media patterns
            social_patterns = {
                'linkedin': r'linkedin\.com',
                'twitter': r'twitter\.com',
                'facebook': r'facebook\.com',
                'instagram': r'instagram\.com',
                'youtube': r'youtube\.com'
            }
            
            # Find all links
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '')
                for platform, pattern in social_patterns.items():
                    if re.search(pattern, href, re.IGNORECASE):
                        social_links[platform] = href
                        break
            
            return social_links
            
        except Exception as e:
            logger.error(f"Error extracting social links: {str(e)}")
            return {}
    
    def _extract_industry_keywords(self, soup: BeautifulSoup) -> List[str]:
        """Extract industry-related keywords from webpage"""
        try:
            # Common industry keywords
            industry_keywords = [
                'software', 'technology', 'saas', 'cloud', 'ai', 'artificial intelligence',
                'machine learning', 'data', 'analytics', 'fintech', 'healthtech', 'edtech',
                'ecommerce', 'retail', 'manufacturing', 'healthcare', 'finance', 'banking',
                'insurance', 'real estate', 'construction', 'energy', 'utilities', 'transportation',
                'logistics', 'supply chain', 'marketing', 'advertising', 'media', 'entertainment'
            ]
            
            text = soup.get_text().lower()
            found_keywords = []
            
            for keyword in industry_keywords:
                if keyword in text:
                    found_keywords.append(keyword)
            
            return found_keywords
            
        except Exception as e:
            logger.error(f"Error extracting industry keywords: {str(e)}")
            return []
    
    async def search_multiple_engines(self, query: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """Search multiple engines and combine results"""
        try:
            logger.info(f"Searching multiple engines for: {query}")
            
            # Search all engines concurrently
            tasks = [
                self.search_duckduckgo(query, max_results),
                self.search_google(query, max_results),
                self.search_bing(query, max_results)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Combine results
            all_results = []
            for engine_results in results:
                if isinstance(engine_results, list):
                    all_results.extend(engine_results)
                else:
                    logger.error(f"Engine search failed: {engine_results}")
            
            # Remove duplicates based on URL
            unique_results = self._deduplicate_results(all_results)
            
            logger.info(f"Found {len(unique_results)} unique results from multiple engines")
            return unique_results
            
        except Exception as e:
            logger.error(f"Error searching multiple engines: {str(e)}")
            return []
    
    def _deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate results based on URL"""
        try:
            seen_urls = set()
            unique_results = []
            
            for result in results:
                url = result.get('url', '')
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    unique_results.append(result)
            
            return unique_results
            
        except Exception as e:
            logger.error(f"Error deduplicating results: {str(e)}")
            return results
    
    async def close(self):
        """Close the HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def __del__(self):
        """Cleanup on deletion"""
        if self.session and not self.session.closed:
            asyncio.create_task(self.session.close())
