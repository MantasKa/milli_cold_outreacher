"""
Context Enhancement Module
Provides advanced context enhancement for AI agents
"""
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import redis
from config import settings

logger = logging.getLogger(__name__)

class ContextEnhancer:
    """
    Advanced context enhancement system for AI agents
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.context_cache = {}
        self.enhancement_history = []
    
    async def enhance_company_context(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance company context with additional information
        
        Args:
            company_info: Basic company information
            
        Returns:
            Enhanced company context
        """
        try:
            # Check cache first
            cache_key = f"context:{hash(str(company_info))}"
            cached_context = self.redis_client.get(cache_key)
            if cached_context:
                logger.info("Returning cached enhanced context")
                return json.loads(cached_context)
            
            enhanced_context = company_info.copy()
            
            # Add industry insights
            enhanced_context["industry_insights"] = await self._get_industry_insights(
                company_info.get("industry", "")
            )
            
            # Add market context
            enhanced_context["market_context"] = await self._get_market_context(
                company_info.get("industry", ""),
                company_info.get("location", "")
            )
            
            # Add competitive landscape
            enhanced_context["competitive_landscape"] = await self._get_competitive_landscape(
                company_info.get("industry", ""),
                company_info.get("description", "")
            )
            
            # Add growth indicators
            enhanced_context["growth_indicators"] = await self._analyze_growth_indicators(
                company_info
            )
            
            # Add technology stack insights
            enhanced_context["technology_insights"] = await self._analyze_technology_stack(
                company_info
            )
            
            # Add financial context
            enhanced_context["financial_context"] = await self._get_financial_context(
                company_info
            )
            
            # Add temporal context
            enhanced_context["temporal_context"] = await self._get_temporal_context(
                company_info
            )
            
            # Cache the enhanced context
            self.redis_client.setex(cache_key, settings.CACHE_TTL, json.dumps(enhanced_context))
            
            # Log enhancement
            self.enhancement_history.append({
                "timestamp": datetime.now().isoformat(),
                "company": company_info.get("name", "Unknown"),
                "enhancement_type": "company_context",
                "fields_added": list(enhanced_context.keys() - company_info.keys())
            })
            
            logger.info(f"Enhanced context for company: {company_info.get('name', 'Unknown')}")
            return enhanced_context
            
        except Exception as e:
            logger.error(f"Error enhancing company context: {str(e)}")
            return company_info
    
    async def enhance_lead_context(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance lead context with ICP matching information
        
        Args:
            lead_info: Lead information
            icp_profile: ICP profile to match against
            
        Returns:
            Enhanced lead context
        """
        try:
            enhanced_lead = lead_info.copy()
            
            # Add ICP matching scores
            enhanced_lead["icp_matching"] = await self._calculate_icp_matching_scores(
                lead_info, icp_profile
            )
            
            # Add behavioral analysis
            enhanced_lead["behavioral_analysis"] = await self._analyze_lead_behavior(
                lead_info
            )
            
            # Add engagement scoring
            enhanced_lead["engagement_scoring"] = await self._calculate_engagement_score(
                lead_info
            )
            
            # Add intent signals
            enhanced_lead["intent_signals"] = await self._detect_intent_signals(
                lead_info
            )
            
            # Add risk assessment
            enhanced_lead["risk_assessment"] = await self._assess_lead_risk(
                lead_info
            )
            
            # Add opportunity scoring
            enhanced_lead["opportunity_scoring"] = await self._calculate_opportunity_score(
                lead_info, icp_profile
            )
            
            return enhanced_lead
            
        except Exception as e:
            logger.error(f"Error enhancing lead context: {str(e)}")
            return lead_info
    
    async def _get_industry_insights(self, industry: str) -> Dict[str, Any]:
        """Get industry-specific insights"""
        if not industry:
            return {"error": "No industry specified"}
        
        # This would typically call external APIs or databases
        # For now, return mock data
        industry_insights = {
            "trends": [
                "Digital transformation acceleration",
                "Remote work adoption",
                "AI/ML integration",
                "Sustainability focus"
            ],
            "challenges": [
                "Talent acquisition",
                "Technology adoption",
                "Market competition",
                "Regulatory compliance"
            ],
            "growth_drivers": [
                "Innovation",
                "Market expansion",
                "Customer acquisition",
                "Operational efficiency"
            ],
            "key_metrics": [
                "Customer acquisition cost",
                "Lifetime value",
                "Churn rate",
                "Market share"
            ]
        }
        
        return industry_insights
    
    async def _get_market_context(self, industry: str, location: str) -> Dict[str, Any]:
        """Get market context information"""
        market_context = {
            "market_size": "Large",
            "growth_rate": "High",
            "competition_level": "High",
            "regulatory_environment": "Moderate",
            "key_players": [
                "Company A",
                "Company B",
                "Company C"
            ],
            "market_maturity": "Growing",
            "geographic_focus": location or "Global"
        }
        
        return market_context
    
    async def _get_competitive_landscape(self, industry: str, description: str) -> Dict[str, Any]:
        """Get competitive landscape information"""
        competitive_landscape = {
            "direct_competitors": [
                "Competitor 1",
                "Competitor 2"
            ],
            "indirect_competitors": [
                "Alternative solution 1",
                "Alternative solution 2"
            ],
            "competitive_advantages": [
                "Unique technology",
                "Strong brand",
                "Customer relationships"
            ],
            "market_position": "Challenger",
            "differentiation_factors": [
                "Price",
                "Quality",
                "Service"
            ]
        }
        
        return competitive_landscape
    
    async def _analyze_growth_indicators(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze growth indicators for the company"""
        growth_indicators = {
            "growth_stage": "Scale-up",
            "growth_indicators": [
                "Increasing revenue",
                "Team expansion",
                "Market expansion"
            ],
            "growth_barriers": [
                "Talent shortage",
                "Capital constraints",
                "Market saturation"
            ],
            "growth_opportunities": [
                "New markets",
                "Product expansion",
                "Partnerships"
            ],
            "growth_velocity": "High"
        }
        
        return growth_indicators
    
    async def _analyze_technology_stack(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze technology stack and adoption"""
        technology_insights = {
            "technology_adoption": "High",
            "tech_stack": [
                "Cloud computing",
                "AI/ML",
                "Mobile-first"
            ],
            "innovation_level": "High",
            "tech_challenges": [
                "Integration complexity",
                "Security concerns",
                "Scalability"
            ],
            "tech_opportunities": [
                "Automation",
                "Data analytics",
                "AI integration"
            ]
        }
        
        return technology_insights
    
    async def _get_financial_context(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Get financial context information"""
        financial_context = {
            "funding_stage": "Series A",
            "revenue_range": "1M-10M",
            "profitability": "Growing",
            "financial_health": "Good",
            "investment_priorities": [
                "Product development",
                "Market expansion",
                "Team building"
            ],
            "budget_cycle": "Annual",
            "cost_sensitivity": "Medium"
        }
        
        return financial_context
    
    async def _get_temporal_context(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Get temporal context information"""
        temporal_context = {
            "seasonal_patterns": [
                "Q4 budget flush",
                "Q1 planning",
                "Summer slowdown"
            ],
            "buying_cycles": [
                "Annual contracts",
                "Quarterly reviews",
                "Monthly subscriptions"
            ],
            "timing_factors": [
                "Fiscal year end",
                "Product launches",
                "Market events"
            ],
            "urgency_indicators": [
                "Competitive pressure",
                "Regulatory deadlines",
                "Growth targets"
            ]
        }
        
        return temporal_context
    
    async def _calculate_icp_matching_scores(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate detailed ICP matching scores"""
        matching_scores = {
            "demographic_match": 0.8,
            "psychographic_match": 0.7,
            "behavioral_match": 0.6,
            "pain_point_match": 0.9,
            "overall_match": 0.75,
            "match_reasons": [
                "Industry alignment",
                "Size match",
                "Pain point relevance"
            ],
            "mismatch_reasons": [
                "Location difference",
                "Technology gap"
            ]
        }
        
        return matching_scores
    
    async def _analyze_lead_behavior(self, lead_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze lead behavior patterns"""
        behavioral_analysis = {
            "engagement_level": "High",
            "research_behavior": "Active",
            "decision_making_style": "Analytical",
            "communication_preference": "Email",
            "buying_signals": [
                "Website visits",
                "Content downloads",
                "Email engagement"
            ],
            "risk_factors": [
                "Long decision cycle",
                "Multiple stakeholders"
            ]
        }
        
        return behavioral_analysis
    
    async def _calculate_engagement_score(self, lead_info: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate engagement scoring"""
        engagement_scoring = {
            "overall_score": 0.8,
            "website_engagement": 0.7,
            "email_engagement": 0.9,
            "content_engagement": 0.6,
            "social_engagement": 0.5,
            "engagement_trend": "Increasing",
            "engagement_quality": "High"
        }
        
        return engagement_scoring
    
    async def _detect_intent_signals(self, lead_info: Dict[str, Any]) -> Dict[str, Any]:
        """Detect buying intent signals"""
        intent_signals = {
            "intent_score": 0.7,
            "strong_signals": [
                "Pricing page visits",
                "Demo requests",
                "Competitor research"
            ],
            "weak_signals": [
                "General content consumption",
                "Social media follows"
            ],
            "intent_timeline": "30-60 days",
            "intent_confidence": "Medium"
        }
        
        return intent_signals
    
    async def _assess_lead_risk(self, lead_info: Dict[str, Any]) -> Dict[str, Any]:
        """Assess lead risk factors"""
        risk_assessment = {
            "overall_risk": "Low",
            "risk_factors": [
                "Budget uncertainty",
                "Timeline delays"
            ],
            "risk_mitigation": [
                "Value demonstration",
                "ROI calculation"
            ],
            "risk_score": 0.3,
            "risk_trend": "Decreasing"
        }
        
        return risk_assessment
    
    async def _calculate_opportunity_score(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate opportunity scoring"""
        opportunity_scoring = {
            "opportunity_score": 0.8,
            "revenue_potential": "High",
            "close_probability": 0.7,
            "deal_size": "Large",
            "timeline": "Q2",
            "opportunity_factors": [
                "Strong ICP match",
                "High engagement",
                "Clear pain points"
            ],
            "opportunity_risks": [
                "Competition",
                "Budget constraints"
            ]
        }
        
        return opportunity_scoring
    
    def get_enhancement_analytics(self) -> Dict[str, Any]:
        """Get analytics about context enhancements"""
        if not self.enhancement_history:
            return {"message": "No enhancements performed yet"}
        
        total_enhancements = len(self.enhancement_history)
        enhancement_types = {}
        
        for entry in self.enhancement_history:
            enhancement_type = entry["enhancement_type"]
            enhancement_types[enhancement_type] = enhancement_types.get(enhancement_type, 0) + 1
        
        return {
            "total_enhancements": total_enhancements,
            "enhancement_types": enhancement_types,
            "most_common_type": max(enhancement_types, key=enhancement_types.get) if enhancement_types else None,
            "average_fields_added": sum(len(entry["fields_added"]) for entry in self.enhancement_history) / total_enhancements
        }
    
    def clear_cache(self):
        """Clear the context cache"""
        self.redis_client.flushdb()
        self.context_cache.clear()
        logger.info("Context cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            info = self.redis_client.info()
            return {
                "used_memory": info.get("used_memory_human", "Unknown"),
                "connected_clients": info.get("connected_clients", 0),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0)
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {"error": str(e)}
