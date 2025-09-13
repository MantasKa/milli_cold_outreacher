"""
Social Media Integration
Provides social media scraping capabilities for lead discovery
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

class SocialMediaScraper:
    """
    Social media scraper for lead discovery
    """
    
    def __init__(self):
        self.session = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.platforms = {
            "linkedin": "https://www.linkedin.com",
            "twitter": "https://twitter.com",
            "facebook": "https://www.facebook.com"
        }
    
    async def scrape_linkedin_profile(self, company_name: str) -> Dict[str, Any]:
        """
        Scrape LinkedIn company profile
        
        Args:
            company_name: Name of the company
            
        Returns:
            LinkedIn profile data
        """
        try:
            logger.info(f"Scraping LinkedIn profile for: {company_name}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Search for company on LinkedIn
            search_url = f"{self.platforms['linkedin']}/search/results/companies/"
            params = {
                "keywords": company_name,
                "origin": "GLOBAL_SEARCH_HEADER"
            }
            
            async with self.session.get(
                search_url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    profile_data = self._parse_linkedin_company_profile(html, company_name)
                    logger.info(f"Scraped LinkedIn profile for {company_name}")
                    return profile_data
                else:
                    logger.error(f"LinkedIn search failed with status {response.status}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error scraping LinkedIn profile: {str(e)}")
            return {}
    
    async def scrape_twitter_profile(self, company_name: str) -> Dict[str, Any]:
        """
        Scrape Twitter company profile
        
        Args:
            company_name: Name of the company
            
        Returns:
            Twitter profile data
        """
        try:
            logger.info(f"Scraping Twitter profile for: {company_name}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Search for company on Twitter
            search_url = f"{self.platforms['twitter']}/search"
            params = {
                "q": company_name,
                "src": "typed_query",
                "f": "user"
            }
            
            async with self.session.get(
                search_url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    profile_data = self._parse_twitter_company_profile(html, company_name)
                    logger.info(f"Scraped Twitter profile for {company_name}")
                    return profile_data
                else:
                    logger.error(f"Twitter search failed with status {response.status}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error scraping Twitter profile: {str(e)}")
            return {}
    
    async def scrape_facebook_page(self, company_name: str) -> Dict[str, Any]:
        """
        Scrape Facebook company page
        
        Args:
            company_name: Name of the company
            
        Returns:
            Facebook page data
        """
        try:
            logger.info(f"Scraping Facebook page for: {company_name}")
            
            if not self.session:
                self.session = aiohttp.ClientSession(headers=self.headers)
            
            # Search for company on Facebook
            search_url = f"{self.platforms['facebook']}/search"
            params = {
                "q": company_name,
                "type": "pages"
            }
            
            async with self.session.get(
                search_url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    html = await response.text()
                    profile_data = self._parse_facebook_company_page(html, company_name)
                    logger.info(f"Scraped Facebook page for {company_name}")
                    return profile_data
                else:
                    logger.error(f"Facebook search failed with status {response.status}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error scraping Facebook page: {str(e)}")
            return {}
    
    def _parse_linkedin_company_profile(self, html: str, company_name: str) -> Dict[str, Any]:
        """Parse LinkedIn company profile data"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            profile_data = {
                "platform": "linkedin",
                "company_name": company_name,
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Extract company information
            company_info = self._extract_linkedin_company_info(soup)
            if company_info:
                profile_data.update(company_info)
            
            # Extract employee information
            employees = self._extract_linkedin_employees(soup)
            if employees:
                profile_data["employees"] = employees
            
            # Extract recent posts
            posts = self._extract_linkedin_posts(soup)
            if posts:
                profile_data["recent_posts"] = posts
            
            return profile_data
            
        except Exception as e:
            logger.error(f"Error parsing LinkedIn profile: {str(e)}")
            return {"platform": "linkedin", "company_name": company_name, "error": str(e)}
    
    def _parse_twitter_company_profile(self, html: str, company_name: str) -> Dict[str, Any]:
        """Parse Twitter company profile data"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            profile_data = {
                "platform": "twitter",
                "company_name": company_name,
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Extract profile information
            profile_info = self._extract_twitter_profile_info(soup)
            if profile_info:
                profile_data.update(profile_info)
            
            # Extract recent tweets
            tweets = self._extract_twitter_tweets(soup)
            if tweets:
                profile_data["recent_tweets"] = tweets
            
            return profile_data
            
        except Exception as e:
            logger.error(f"Error parsing Twitter profile: {str(e)}")
            return {"platform": "twitter", "company_name": company_name, "error": str(e)}
    
    def _parse_facebook_company_page(self, html: str, company_name: str) -> Dict[str, Any]:
        """Parse Facebook company page data"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            profile_data = {
                "platform": "facebook",
                "company_name": company_name,
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Extract page information
            page_info = self._extract_facebook_page_info(soup)
            if page_info:
                profile_data.update(page_info)
            
            # Extract recent posts
            posts = self._extract_facebook_posts(soup)
            if posts:
                profile_data["recent_posts"] = posts
            
            return profile_data
            
        except Exception as e:
            logger.error(f"Error parsing Facebook page: {str(e)}")
            return {"platform": "facebook", "company_name": company_name, "error": str(e)}
    
    def _extract_linkedin_company_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract company information from LinkedIn"""
        try:
            company_info = {}
            
            # Extract company description
            description_elem = soup.find('div', class_='org-top-card-summary__info-item')
            if description_elem:
                company_info["description"] = description_elem.get_text(strip=True)
            
            # Extract industry
            industry_elem = soup.find('dd', class_='org-top-card-summary__industry')
            if industry_elem:
                company_info["industry"] = industry_elem.get_text(strip=True)
            
            # Extract company size
            size_elem = soup.find('dd', class_='org-top-card-summary__company-size')
            if size_elem:
                company_info["company_size"] = size_elem.get_text(strip=True)
            
            # Extract location
            location_elem = soup.find('dd', class_='org-top-card-summary__location')
            if location_elem:
                company_info["location"] = location_elem.get_text(strip=True)
            
            # Extract website
            website_elem = soup.find('a', class_='org-top-card-primary-actions__action')
            if website_elem:
                company_info["website"] = website_elem.get('href', '')
            
            return company_info
            
        except Exception as e:
            logger.error(f"Error extracting LinkedIn company info: {str(e)}")
            return {}
    
    def _extract_linkedin_employees(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract employee information from LinkedIn"""
        try:
            employees = []
            
            # Look for employee profiles
            employee_elements = soup.find_all('div', class_='search-result__info')
            
            for elem in employee_elements[:10]:  # Limit to first 10 employees
                try:
                    # Extract name
                    name_elem = elem.find('span', class_='name')
                    name = name_elem.get_text(strip=True) if name_elem else ""
                    
                    # Extract title
                    title_elem = elem.find('p', class_='subline')
                    title = title_elem.get_text(strip=True) if title_elem else ""
                    
                    # Extract profile link
                    link_elem = elem.find('a')
                    profile_link = link_elem.get('href', '') if link_elem else ""
                    
                    if name and title:
                        employees.append({
                            "name": name,
                            "title": title,
                            "profile_link": profile_link
                        })
                        
                except Exception as e:
                    logger.error(f"Error extracting employee info: {str(e)}")
                    continue
            
            return employees
            
        except Exception as e:
            logger.error(f"Error extracting LinkedIn employees: {str(e)}")
            return []
    
    def _extract_linkedin_posts(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract recent posts from LinkedIn"""
        try:
            posts = []
            
            # Look for post elements
            post_elements = soup.find_all('div', class_='feed-shared-update-v2')
            
            for elem in post_elements[:5]:  # Limit to first 5 posts
                try:
                    # Extract post text
                    text_elem = elem.find('div', class_='feed-shared-text')
                    text = text_elem.get_text(strip=True) if text_elem else ""
                    
                    # Extract post time
                    time_elem = elem.find('time')
                    post_time = time_elem.get('datetime', '') if time_elem else ""
                    
                    if text:
                        posts.append({
                            "text": text,
                            "time": post_time
                        })
                        
                except Exception as e:
                    logger.error(f"Error extracting post: {str(e)}")
                    continue
            
            return posts
            
        except Exception as e:
            logger.error(f"Error extracting LinkedIn posts: {str(e)}")
            return []
    
    def _extract_twitter_profile_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract profile information from Twitter"""
        try:
            profile_info = {}
            
            # Extract bio
            bio_elem = soup.find('div', class_='css-901oao')
            if bio_elem:
                profile_info["bio"] = bio_elem.get_text(strip=True)
            
            # Extract follower count
            followers_elem = soup.find('a', href=re.compile(r'/followers'))
            if followers_elem:
                followers_text = followers_elem.get_text(strip=True)
                profile_info["followers"] = self._extract_number_from_text(followers_text)
            
            # Extract following count
            following_elem = soup.find('a', href=re.compile(r'/following'))
            if following_elem:
                following_text = following_elem.get_text(strip=True)
                profile_info["following"] = self._extract_number_from_text(following_text)
            
            # Extract location
            location_elem = soup.find('span', class_='css-901oao')
            if location_elem:
                profile_info["location"] = location_elem.get_text(strip=True)
            
            return profile_info
            
        except Exception as e:
            logger.error(f"Error extracting Twitter profile info: {str(e)}")
            return {}
    
    def _extract_twitter_tweets(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract recent tweets from Twitter"""
        try:
            tweets = []
            
            # Look for tweet elements
            tweet_elements = soup.find_all('div', class_='css-1dbjc4n')
            
            for elem in tweet_elements[:5]:  # Limit to first 5 tweets
                try:
                    # Extract tweet text
                    text_elem = elem.find('div', class_='css-901oao')
                    text = text_elem.get_text(strip=True) if text_elem else ""
                    
                    # Extract tweet time
                    time_elem = elem.find('time')
                    tweet_time = time_elem.get('datetime', '') if time_elem else ""
                    
                    if text:
                        tweets.append({
                            "text": text,
                            "time": tweet_time
                        })
                        
                except Exception as e:
                    logger.error(f"Error extracting tweet: {str(e)}")
                    continue
            
            return tweets
            
        except Exception as e:
            logger.error(f"Error extracting Twitter tweets: {str(e)}")
            return []
    
    def _extract_facebook_page_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract page information from Facebook"""
        try:
            page_info = {}
            
            # Extract page description
            description_elem = soup.find('div', class_='_4-u2 _4-u8')
            if description_elem:
                page_info["description"] = description_elem.get_text(strip=True)
            
            # Extract page category
            category_elem = soup.find('div', class_='_4-u2 _4-u8')
            if category_elem:
                page_info["category"] = category_elem.get_text(strip=True)
            
            # Extract page likes
            likes_elem = soup.find('span', class_='_4-u2 _4-u8')
            if likes_elem:
                likes_text = likes_elem.get_text(strip=True)
                page_info["likes"] = self._extract_number_from_text(likes_text)
            
            return page_info
            
        except Exception as e:
            logger.error(f"Error extracting Facebook page info: {str(e)}")
            return {}
    
    def _extract_facebook_posts(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract recent posts from Facebook"""
        try:
            posts = []
            
            # Look for post elements
            post_elements = soup.find_all('div', class_='_4-u2 _4-u8')
            
            for elem in post_elements[:5]:  # Limit to first 5 posts
                try:
                    # Extract post text
                    text_elem = elem.find('div', class_='_4-u2 _4-u8')
                    text = text_elem.get_text(strip=True) if text_elem else ""
                    
                    # Extract post time
                    time_elem = elem.find('abbr')
                    post_time = time_elem.get('title', '') if time_elem else ""
                    
                    if text:
                        posts.append({
                            "text": text,
                            "time": post_time
                        })
                        
                except Exception as e:
                    logger.error(f"Error extracting post: {str(e)}")
                    continue
            
            return posts
            
        except Exception as e:
            logger.error(f"Error extracting Facebook posts: {str(e)}")
            return []
    
    def _extract_number_from_text(self, text: str) -> int:
        """Extract number from text (e.g., '1.2K' -> 1200)"""
        try:
            # Remove non-numeric characters except K, M, B
            clean_text = re.sub(r'[^\d.KMB]', '', text.upper())
            
            if 'K' in clean_text:
                number = float(clean_text.replace('K', '')) * 1000
            elif 'M' in clean_text:
                number = float(clean_text.replace('M', '')) * 1000000
            elif 'B' in clean_text:
                number = float(clean_text.replace('B', '')) * 1000000000
            else:
                number = float(clean_text) if clean_text else 0
            
            return int(number)
            
        except Exception as e:
            logger.error(f"Error extracting number from text: {str(e)}")
            return 0
    
    async def scrape_all_platforms(self, company_name: str) -> Dict[str, Any]:
        """Scrape all social media platforms for a company"""
        try:
            logger.info(f"Scraping all social media platforms for: {company_name}")
            
            # Scrape all platforms concurrently
            tasks = [
                self.scrape_linkedin_profile(company_name),
                self.scrape_twitter_profile(company_name),
                self.scrape_facebook_page(company_name)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Combine results
            all_data = {
                "company_name": company_name,
                "scraped_at": datetime.utcnow().isoformat(),
                "platforms": {}
            }
            
            platform_names = ["linkedin", "twitter", "facebook"]
            for i, result in enumerate(results):
                if isinstance(result, dict) and not result.get("error"):
                    all_data["platforms"][platform_names[i]] = result
                else:
                    logger.error(f"Failed to scrape {platform_names[i]}: {result}")
            
            logger.info(f"Scraped {len(all_data['platforms'])} platforms for {company_name}")
            return all_data
            
        except Exception as e:
            logger.error(f"Error scraping all platforms: {str(e)}")
            return {"company_name": company_name, "error": str(e)}
    
    async def close(self):
        """Close the HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def __del__(self):
        """Cleanup on deletion"""
        if self.session and not self.session.closed:
            asyncio.create_task(self.session.close())
