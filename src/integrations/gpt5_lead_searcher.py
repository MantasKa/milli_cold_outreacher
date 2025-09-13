"""
Multi-Source Lead Searcher with GPT-5
Uses GPT-5 to intelligently search multiple data sources for leads
"""
import asyncio
import logging
from typing import Dict, List, Any, Optional
import json
import aiohttp
from datetime import datetime
from config import settings
from core.multi_model_manager import ModelType
from core.icp_prompt_generator import ICPPromptGenerator

logger = logging.getLogger(__name__)

class MultiSourceLeadSearcher:
    """
    Multi-source lead searcher using GPT-5 for intelligent search
    """
    
    def __init__(self):
        self.openai_client = None  # Will be initialized when needed
        self.gpt5_model = settings.GPT5_MODEL_NAME
        self.prompt_generator = ICPPromptGenerator()
        self.search_strategies = []
        self.session = None
        
    async def search_leads(self, icp_profile: Dict[str, Any], 
                          search_parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search for leads using multiple sources with GPT-5 intelligence
        
        Args:
            icp_profile: ICP profile data
            search_parameters: Search configuration
            
        Returns:
            List of discovered leads
        """
        try:
            logger.info("Starting multi-source lead search with GPT-5")
            
            # Generate search strategies using GPT-5
            strategies = await self._generate_search_strategies(icp_profile, search_parameters)
            
            # Execute search strategies
            all_leads = []
            for strategy in strategies:
                leads = await self._execute_search_strategy(strategy, icp_profile)
                all_leads.extend(leads)
            
            # Deduplicate leads
            unique_leads = self._deduplicate_leads(all_leads)
            
            # Rank leads using GPT-5
            ranked_leads = await self._rank_leads_with_gpt5(unique_leads, icp_profile)
            
            logger.info(f"Found {len(ranked_leads)} unique leads from {len(all_leads)} total results")
            return ranked_leads
            
        except Exception as e:
            logger.error(f"Error in multi-source lead search: {str(e)}")
            return []
    
    async def _generate_search_strategies(self, icp_profile: Dict[str, Any], 
                                        search_parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate search strategies using GPT-5"""
        try:
            # Create strategy generation prompt
            prompt = self._create_strategy_prompt(icp_profile, search_parameters)
            
            # Call GPT-5 to generate strategies
            response = await self._call_gpt5(prompt)
            
            # Parse strategies from response
            strategies = self._parse_strategies(response)
            
            # Store strategies for tracking
            self.search_strategies = strategies
            
            logger.info(f"Generated {len(strategies)} search strategies")
            return strategies
            
        except Exception as e:
            logger.error(f"Error generating search strategies: {str(e)}")
            return self._get_default_strategies(icp_profile, search_parameters)
    
    async def _execute_search_strategy(self, strategy: Dict[str, Any], 
                                     icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Execute a specific search strategy"""
        try:
            strategy_type = strategy.get("type", "web")
            queries = strategy.get("queries", [])
            
            leads = []
            
            if strategy_type == "web":
                leads = await self._search_platform_with_gpt5("web", queries, icp_profile)
            elif strategy_type == "social":
                leads = await self._search_platform_with_gpt5("social", queries, icp_profile)
            elif strategy_type == "industry":
                leads = await self._search_platform_with_gpt5("industry", queries, icp_profile)
            elif strategy_type == "api":
                leads = await self._search_platform_with_gpt5("api", queries, icp_profile)
            
            # Add strategy metadata to leads
            for lead in leads:
                lead["search_strategy"] = strategy.get("name", "unknown")
                lead["strategy_type"] = strategy_type
            
            return leads
            
        except Exception as e:
            logger.error(f"Error executing search strategy: {str(e)}")
            return []
    
    async def _search_platform_with_gpt5(self, platform: str, queries: List[str], 
                                       icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search a specific platform using GPT-5 intelligence"""
        try:
            leads = []
            
            for query in queries:
                # Create platform-specific search prompt
                search_prompt = self._create_platform_search_prompt(platform, query, icp_profile)
                
                # Use GPT-5 to generate search results
                response = await self._call_gpt5(search_prompt)
                
                # Parse leads from response
                query_leads = self._parse_leads_from_response(response, platform, query)
                leads.extend(query_leads)
            
            return leads
            
        except Exception as e:
            logger.error(f"Error searching platform {platform}: {str(e)}")
            return []
    
    async def _rank_leads_with_gpt5(self, leads: List[Dict[str, Any]], 
                                  icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Rank leads using GPT-5 intelligence"""
        try:
            if not leads:
                return leads
            
            # Create ranking prompt
            ranking_prompt = self._create_ranking_prompt(leads, icp_profile)
            
            # Call GPT-5 for ranking
            response = await self._call_gpt5(ranking_prompt)
            
            # Parse ranked leads
            ranked_leads = self._parse_ranked_leads(response, leads)
            
            return ranked_leads
            
        except Exception as e:
            logger.error(f"Error ranking leads: {str(e)}")
            return leads
    
    async def _call_gpt5(self, prompt: str) -> str:
        """Call GPT-5 with prompt"""
        try:
            # This is a placeholder for actual GPT-5 API call
            # In a real implementation, this would call the OpenAI API
            
            logger.info(f"Calling GPT-5 with prompt: {prompt[:100]}...")
            
            # Mock response for now
            if "strategy" in prompt.lower():
                return self._get_mock_strategy_response()
            elif "search" in prompt.lower():
                return self._get_mock_search_response()
            elif "rank" in prompt.lower():
                return self._get_mock_ranking_response()
            else:
                return "{}"
                
        except Exception as e:
            logger.error(f"Error calling GPT-5: {str(e)}")
            return "{}"
    
    def _create_strategy_prompt(self, icp_profile: Dict[str, Any], 
                              search_parameters: Dict[str, Any]) -> str:
        """Create prompt for strategy generation"""
        return f"""
        Based on this ICP profile, generate comprehensive search strategies to find potential leads.
        
        ICP Profile:
        {json.dumps(icp_profile, indent=2)}
        
        Search Parameters:
        {json.dumps(search_parameters, indent=2)}
        
        Generate search strategies for:
        1. Web search (Google, DuckDuckGo, etc.)
        2. Social media (LinkedIn, Twitter, etc.)
        3. Industry databases and directories
        4. API-based searches
        
        For each strategy, provide:
        - Strategy name
        - Platform type
        - Specific search queries
        - Expected results
        - Success criteria
        
        Return as JSON array of strategy objects.
        """
    
    def _create_platform_search_prompt(self, platform: str, query: str, 
                                     icp_profile: Dict[str, Any]) -> str:
        """Create prompt for platform-specific search"""
        return f"""
        Search for leads on {platform} using this query: "{query}"
        
        ICP Profile Context:
        {json.dumps(icp_profile, indent=2)}
        
        Find companies and contacts that match the ICP criteria.
        For each lead found, provide:
        - Company name
        - Industry
        - Company size
        - Location
        - Website
        - Key contacts (if available)
        - Relevance score (1-10)
        - Match reasons
        
        Return as JSON array of lead objects.
        """
    
    def _create_ranking_prompt(self, leads: List[Dict[str, Any]], 
                             icp_profile: Dict[str, Any]) -> str:
        """Create prompt for lead ranking"""
        return f"""
        Rank these leads by their fit with the ICP profile:
        
        ICP Profile:
        {json.dumps(icp_profile, indent=2)}
        
        Leads to rank:
        {json.dumps(leads, indent=2)}
        
        Rank each lead by:
        1. ICP fit score (1-10)
        2. Company size match
        3. Industry alignment
        4. Pain point relevance
        5. Decision maker availability
        6. Overall quality
        
        Return the leads sorted by rank with updated scores.
        """
    
    def _parse_strategies(self, response: str) -> List[Dict[str, Any]]:
        """Parse search strategies from GPT-5 response"""
        try:
            data = json.loads(response)
            if isinstance(data, list):
                return data
            else:
                return []
        except json.JSONDecodeError:
            logger.error("Failed to parse strategies from GPT-5 response")
            return []
    
    def _parse_leads_from_response(self, response: str, platform: str, query: str) -> List[Dict[str, Any]]:
        """Parse leads from GPT-5 search response"""
        try:
            data = json.loads(response)
            if isinstance(data, list):
                # Add platform and query metadata
                for lead in data:
                    lead["source"] = platform
                    lead["search_query"] = query
                    lead["discovered_at"] = datetime.utcnow().isoformat()
                return data
            else:
                return []
        except json.JSONDecodeError:
            logger.error("Failed to parse leads from GPT-5 response")
            return []
    
    def _parse_ranked_leads(self, response: str, original_leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Parse ranked leads from GPT-5 response"""
        try:
            data = json.loads(response)
            if isinstance(data, list):
                return data
            else:
                return original_leads
        except json.JSONDecodeError:
            logger.error("Failed to parse ranked leads from GPT-5 response")
            return original_leads
    
    def _deduplicate_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate leads"""
        try:
            seen = set()
            unique_leads = []
            
            for lead in leads:
                # Create unique key
                company_name = lead.get("company_name", "").lower().strip()
                domain = lead.get("website", "").lower().strip()
                key = f"{company_name}|{domain}"
                
                if key not in seen and company_name:
                    seen.add(key)
                    unique_leads.append(lead)
            
            return unique_leads
            
        except Exception as e:
            logger.error(f"Error deduplicating leads: {str(e)}")
            return leads
    
    def _get_default_strategies(self, icp_profile: Dict[str, Any], 
                              search_parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get default search strategies when GPT-5 fails"""
        return [
            {
                "name": "Web Search Strategy",
                "type": "web",
                "queries": [
                    f"Find {icp_profile.get('company_size', 'mid-size')} companies in {icp_profile.get('industry', 'technology')}",
                    f"Search for {icp_profile.get('industry', 'technology')} companies hiring",
                    f"Find {icp_profile.get('industry', 'technology')} companies with {icp_profile.get('pain_points', ['growth challenges'])}"
                ]
            },
            {
                "name": "Social Media Strategy",
                "type": "social",
                "queries": [
                    f"Find {icp_profile.get('decision_makers', ['CTO'])} on LinkedIn",
                    f"Search for {icp_profile.get('industry', 'technology')} professionals",
                    f"Find {icp_profile.get('industry', 'technology')} companies on Twitter"
                ]
            },
            {
                "name": "Industry Database Strategy",
                "type": "industry",
                "queries": [
                    f"Search {icp_profile.get('industry', 'technology')} industry databases",
                    f"Find {icp_profile.get('industry', 'technology')} company directories",
                    f"Search {icp_profile.get('industry', 'technology')} trade associations"
                ]
            }
        ]
    
    def _get_mock_strategy_response(self) -> str:
        """Get mock strategy response for testing"""
        return json.dumps([
            {
                "name": "Web Search Strategy",
                "type": "web",
                "queries": [
                    "Find mid-size companies in technology industry",
                    "Search for technology companies hiring",
                    "Find technology companies with growth challenges"
                ],
                "expected_results": 50,
                "success_criteria": "Find 10+ qualified leads"
            },
            {
                "name": "LinkedIn Strategy",
                "type": "social",
                "queries": [
                    "Find CTOs on LinkedIn",
                    "Search for technology professionals",
                    "Find technology companies on LinkedIn"
                ],
                "expected_results": 30,
                "success_criteria": "Find 5+ qualified contacts"
            }
        ])
    
    def _get_mock_search_response(self) -> str:
        """Get mock search response for testing"""
        return json.dumps([
            {
                "company_name": "TechCorp Inc",
                "industry": "Technology",
                "company_size": "Mid-size",
                "location": "San Francisco, CA",
                "website": "https://techcorp.com",
                "key_contacts": ["John Smith (CTO)", "Jane Doe (VP Engineering)"],
                "relevance_score": 8,
                "match_reasons": ["Matches company size", "Relevant industry", "Has key decision makers"]
            },
            {
                "company_name": "DataFlow Systems",
                "industry": "Technology",
                "company_size": "Mid-size",
                "location": "Austin, TX",
                "website": "https://dataflow.com",
                "key_contacts": ["Mike Johnson (CTO)"],
                "relevance_score": 7,
                "match_reasons": ["Matches company size", "Relevant industry"]
            }
        ])
    
    def _get_mock_ranking_response(self) -> str:
        """Get mock ranking response for testing"""
        return json.dumps([
            {
                "company_name": "TechCorp Inc",
                "icp_fit_score": 9,
                "company_size_match": 10,
                "industry_alignment": 10,
                "pain_point_relevance": 8,
                "decision_maker_availability": 9,
                "overall_quality": 9
            },
            {
                "company_name": "DataFlow Systems",
                "icp_fit_score": 7,
                "company_size_match": 8,
                "industry_alignment": 9,
                "pain_point_relevance": 6,
                "decision_maker_availability": 7,
                "overall_quality": 7
            }
        ])
    
    async def get_search_analytics(self) -> Dict[str, Any]:
        """Get analytics about search performance"""
        try:
            return {
                "total_strategies": len(self.search_strategies),
                "strategy_types": list(set(s.get("type") for s in self.search_strategies)),
                "total_queries": sum(len(s.get("queries", [])) for s in self.search_strategies),
                "last_search": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting search analytics: {str(e)}")
            return {}
