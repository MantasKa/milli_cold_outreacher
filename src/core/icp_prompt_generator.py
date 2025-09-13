"""
ICP Prompt Generator
Generates search prompts based on ICP profiles for lead discovery
"""
import logging
from typing import Dict, List, Any
import json
from config import settings

logger = logging.getLogger(__name__)

class ICPPromptGenerator:
    """
    Generates search prompts based on ICP profiles
    """
    
    def __init__(self):
        self.prompt_templates = {
            "company_search": {
                "base": "Find {company_size} companies in {industry} industry",
                "with_location": "Find {company_size} companies in {industry} industry located in {location}",
                "with_tech": "Find {company_size} companies in {industry} industry using {technology_stack}",
                "with_funding": "Find {company_size} companies in {industry} industry with {funding_stage} funding"
            },
            "contact_discovery": {
                "base": "Find {decision_makers} at {company_size} {industry} companies",
                "with_pain_points": "Find {decision_makers} at {company_size} {industry} companies dealing with {pain_points}",
                "with_budget": "Find {decision_makers} at {company_size} {industry} companies with {budget_range} budget",
                "with_timing": "Find {decision_makers} at {company_size} {industry} companies looking to {ideal_timing}"
            },
            "industry_specific": {
                "saas": "Find SaaS companies with {company_size} employees using {technology_stack}",
                "ecommerce": "Find e-commerce companies in {industry} with {company_size} revenue",
                "fintech": "Find fintech companies with {funding_stage} funding and {company_size} employees",
                "healthcare": "Find healthcare companies using {technology_stack} with {company_size} employees"
            },
            "pain_point_targeting": {
                "base": "Find companies struggling with {pain_points}",
                "with_industry": "Find {industry} companies struggling with {pain_points}",
                "with_size": "Find {company_size} companies struggling with {pain_points}",
                "with_tech": "Find companies using {technology_stack} struggling with {pain_points}"
            }
        }
    
    def generate_search_prompts(self, icp_profile: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Generate search prompts based on ICP profile
        
        Args:
            icp_profile: ICP profile data
            
        Returns:
            Dictionary of prompts by category
        """
        try:
            logger.info("Generating search prompts from ICP profile")
            
            prompts = {
                "web": [],
                "social": [],
                "industry": [],
                "company_search": [],
                "contact_discovery": [],
                "pain_point_targeting": []
            }
            
            # Generate company search prompts
            prompts["company_search"] = self._generate_company_search_queries(icp_profile)
            prompts["web"].extend(prompts["company_search"])
            
            # Generate contact discovery prompts
            prompts["contact_discovery"] = self._generate_contact_discovery_queries(icp_profile)
            prompts["social"].extend(prompts["contact_discovery"])
            
            # Generate industry-specific prompts
            prompts["industry"] = self._generate_industry_specific_queries(icp_profile)
            prompts["industry"].extend(prompts["industry"])
            
            # Generate pain point targeting prompts
            prompts["pain_point_targeting"] = self._generate_pain_point_queries(icp_profile)
            prompts["web"].extend(prompts["pain_point_targeting"])
            
            # Add generic prompts
            prompts["web"].extend(self._generate_generic_web_queries(icp_profile))
            prompts["social"].extend(self._generate_generic_social_queries(icp_profile))
            
            # Remove duplicates and filter empty prompts
            for category in prompts:
                prompts[category] = list(set(filter(None, prompts[category])))
            
            logger.info(f"Generated {sum(len(p) for p in prompts.values())} total prompts")
            return prompts
            
        except Exception as e:
            logger.error(f"Error generating search prompts: {str(e)}")
            return self._get_fallback_prompts(icp_profile)
    
    def _generate_company_search_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate company search queries"""
        try:
            queries = []
            
            # Extract profile data
            industry = icp_profile.get("industry", "technology")
            company_size = icp_profile.get("company_size", "mid-size")
            location = icp_profile.get("location")
            technology_stack = icp_profile.get("technology_stack", [])
            funding_stage = icp_profile.get("funding_stage")
            
            # Base company search
            base_query = self.prompt_templates["company_search"]["base"].format(
                company_size=company_size,
                industry=industry
            )
            queries.append(base_query)
            
            # Location-specific search
            if location:
                location_query = self.prompt_templates["company_search"]["with_location"].format(
                    company_size=company_size,
                    industry=industry,
                    location=location
                )
                queries.append(location_query)
            
            # Technology-specific search
            if technology_stack:
                tech_query = self.prompt_templates["company_search"]["with_tech"].format(
                    company_size=company_size,
                    industry=industry,
                    technology_stack=", ".join(technology_stack)
                )
                queries.append(tech_query)
            
            # Funding-specific search
            if funding_stage:
                funding_query = self.prompt_templates["company_search"]["with_funding"].format(
                    company_size=company_size,
                    industry=industry,
                    funding_stage=funding_stage
                )
                queries.append(funding_query)
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating company search queries: {str(e)}")
            return []
    
    def _generate_contact_discovery_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate contact discovery queries"""
        try:
            queries = []
            
            # Extract profile data
            decision_makers = icp_profile.get("decision_makers", ["CTO", "VP Engineering"])
            company_size = icp_profile.get("company_size", "mid-size")
            industry = icp_profile.get("industry", "technology")
            pain_points = icp_profile.get("pain_points", [])
            budget_range = icp_profile.get("budget_range")
            ideal_timing = icp_profile.get("ideal_timing")
            
            # Base contact search
            base_query = self.prompt_templates["contact_discovery"]["base"].format(
                decision_makers=", ".join(decision_makers),
                company_size=company_size,
                industry=industry
            )
            queries.append(base_query)
            
            # Pain point-specific search
            if pain_points:
                pain_point_query = self.prompt_templates["contact_discovery"]["with_pain_points"].format(
                    decision_makers=", ".join(decision_makers),
                    company_size=company_size,
                    industry=industry,
                    pain_points=", ".join(pain_points)
                )
                queries.append(pain_point_query)
            
            # Budget-specific search
            if budget_range:
                budget_query = self.prompt_templates["contact_discovery"]["with_budget"].format(
                    decision_makers=", ".join(decision_makers),
                    company_size=company_size,
                    industry=industry,
                    budget_range=budget_range
                )
                queries.append(budget_query)
            
            # Timing-specific search
            if ideal_timing:
                timing_query = self.prompt_templates["contact_discovery"]["with_timing"].format(
                    decision_makers=", ".join(decision_makers),
                    company_size=company_size,
                    industry=industry,
                    ideal_timing=ideal_timing
                )
                queries.append(timing_query)
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating contact discovery queries: {str(e)}")
            return []
    
    def _generate_industry_specific_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate industry-specific queries"""
        try:
            queries = []
            
            # Extract profile data
            industry = icp_profile.get("industry", "technology").lower()
            company_size = icp_profile.get("company_size", "mid-size")
            technology_stack = icp_profile.get("technology_stack", [])
            funding_stage = icp_profile.get("funding_stage")
            
            # Industry-specific templates
            if industry in self.prompt_templates["industry_specific"]:
                template = self.prompt_templates["industry_specific"][industry]
                query = template.format(
                    company_size=company_size,
                    technology_stack=", ".join(technology_stack) if technology_stack else "modern tech",
                    funding_stage=funding_stage or "growth stage"
                )
                queries.append(query)
            
            # Generic industry search
            generic_query = f"Find {company_size} companies in {industry} industry"
            queries.append(generic_query)
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating industry-specific queries: {str(e)}")
            return []
    
    def _generate_pain_point_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate pain point targeting queries"""
        try:
            queries = []
            
            # Extract profile data
            pain_points = icp_profile.get("pain_points", [])
            industry = icp_profile.get("industry", "technology")
            company_size = icp_profile.get("company_size", "mid-size")
            technology_stack = icp_profile.get("technology_stack", [])
            
            if not pain_points:
                return queries
            
            # Base pain point search
            base_query = self.prompt_templates["pain_point_targeting"]["base"].format(
                pain_points=", ".join(pain_points)
            )
            queries.append(base_query)
            
            # Industry-specific pain point search
            industry_query = self.prompt_templates["pain_point_targeting"]["with_industry"].format(
                industry=industry,
                pain_points=", ".join(pain_points)
            )
            queries.append(industry_query)
            
            # Size-specific pain point search
            size_query = self.prompt_templates["pain_point_targeting"]["with_size"].format(
                company_size=company_size,
                pain_points=", ".join(pain_points)
            )
            queries.append(size_query)
            
            # Technology-specific pain point search
            if technology_stack:
                tech_query = self.prompt_templates["pain_point_targeting"]["with_tech"].format(
                    technology_stack=", ".join(technology_stack),
                    pain_points=", ".join(pain_points)
                )
                queries.append(tech_query)
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating pain point queries: {str(e)}")
            return []
    
    def _generate_generic_web_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate generic web search queries"""
        try:
            queries = []
            
            industry = icp_profile.get("industry", "technology")
            company_size = icp_profile.get("company_size", "mid-size")
            
            # Generic web searches
            queries.extend([
                f"{industry} companies {company_size}",
                f"best {industry} companies to work with",
                f"top {company_size} {industry} companies",
                f"{industry} industry leaders",
                f"growing {industry} companies"
            ])
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating generic web queries: {str(e)}")
            return []
    
    def _generate_generic_social_queries(self, icp_profile: Dict[str, Any]) -> List[str]:
        """Generate generic social media queries"""
        try:
            queries = []
            
            industry = icp_profile.get("industry", "technology")
            decision_makers = icp_profile.get("decision_makers", ["CTO", "VP Engineering"])
            
            # Generic social searches
            for role in decision_makers:
                queries.extend([
                    f"{role} {industry} companies",
                    f"{role} {industry} LinkedIn",
                    f"{role} {industry} Twitter",
                    f"{role} {industry} companies hiring"
                ])
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating generic social queries: {str(e)}")
            return []
    
    def _get_fallback_prompts(self, icp_profile: Dict[str, Any]) -> Dict[str, List[str]]:
        """Get fallback prompts when generation fails"""
        return {
            "web": [
                f"Find companies in {icp_profile.get('industry', 'technology')} industry",
                f"Search for {icp_profile.get('company_size', 'mid-size')} companies"
            ],
            "social": [
                f"Find {icp_profile.get('decision_makers', ['CTO'])} on LinkedIn",
                f"Search for {icp_profile.get('industry', 'technology')} professionals"
            ],
            "industry": [
                f"Search {icp_profile.get('industry', 'technology')} industry databases",
                f"Find {icp_profile.get('industry', 'technology')} company directories"
            ],
            "company_search": [],
            "contact_discovery": [],
            "pain_point_targeting": []
        }
    
    def analyze_icp_demographics(self, icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze ICP demographics for prompt optimization"""
        try:
            analysis = {
                "completeness_score": 0,
                "missing_fields": [],
                "strength_indicators": [],
                "optimization_suggestions": []
            }
            
            # Check required fields
            required_fields = ["industry", "company_size", "decision_makers"]
            present_fields = [field for field in required_fields if icp_profile.get(field)]
            
            analysis["completeness_score"] = len(present_fields) / len(required_fields)
            analysis["missing_fields"] = [field for field in required_fields if not icp_profile.get(field)]
            
            # Identify strength indicators
            if icp_profile.get("pain_points"):
                analysis["strength_indicators"].append("pain_points_defined")
            if icp_profile.get("budget_range"):
                analysis["strength_indicators"].append("budget_range_defined")
            if icp_profile.get("technology_stack"):
                analysis["strength_indicators"].append("technology_stack_defined")
            
            # Generate optimization suggestions
            if not icp_profile.get("pain_points"):
                analysis["optimization_suggestions"].append("Define specific pain points for better targeting")
            if not icp_profile.get("budget_range"):
                analysis["optimization_suggestions"].append("Specify budget range for more targeted searches")
            if not icp_profile.get("location"):
                analysis["optimization_suggestions"].append("Add location preferences for geographic targeting")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing ICP demographics: {str(e)}")
            return {"completeness_score": 0, "missing_fields": [], "strength_indicators": [], "optimization_suggestions": []}
    
    def optimize_prompts_for_source(self, prompts: List[str], source_type: str) -> List[str]:
        """Optimize prompts for specific data sources"""
        try:
            optimized = []
            
            for prompt in prompts:
                if source_type == "web":
                    # Optimize for web search engines
                    optimized_prompt = self._optimize_for_web_search(prompt)
                elif source_type == "social":
                    # Optimize for social media platforms
                    optimized_prompt = self._optimize_for_social_search(prompt)
                elif source_type == "industry":
                    # Optimize for industry databases
                    optimized_prompt = self._optimize_for_industry_search(prompt)
                else:
                    optimized_prompt = prompt
                
                optimized.append(optimized_prompt)
            
            return optimized
            
        except Exception as e:
            logger.error(f"Error optimizing prompts for source: {str(e)}")
            return prompts
    
    def _optimize_for_web_search(self, prompt: str) -> str:
        """Optimize prompt for web search engines"""
        # Add search operators and keywords
        optimized = prompt.lower()
        
        # Add industry keywords
        if "company" in optimized:
            optimized = optimized.replace("company", "company OR business OR organization")
        
        # Add size indicators
        if "mid-size" in optimized:
            optimized = optimized.replace("mid-size", "mid-size OR medium OR 50-500 employees")
        
        return optimized
    
    def _optimize_for_social_search(self, prompt: str) -> str:
        """Optimize prompt for social media platforms"""
        # Add social media specific keywords
        optimized = prompt.lower()
        
        # Add LinkedIn specific terms
        if "find" in optimized and "linkedin" not in optimized:
            optimized = optimized.replace("find", "find on LinkedIn")
        
        # Add hashtags
        if "technology" in optimized:
            optimized += " #technology #tech"
        
        return optimized
    
    def _optimize_for_industry_search(self, prompt: str) -> str:
        """Optimize prompt for industry databases"""
        # Add industry-specific terminology
        optimized = prompt.lower()
        
        # Add industry database keywords
        if "companies" in optimized:
            optimized = optimized.replace("companies", "companies OR firms OR enterprises")
        
        return optimized
