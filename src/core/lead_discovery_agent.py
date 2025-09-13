"""
Lead Discovery Agent
Main agent for discovering leads using ICP profiles and GPT-5
"""
import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
from config import settings
from .multi_model_manager import MultiModelManager, ModelType
from .advanced_icp_agent import AdvancedICPGenerationAgent
from .prompt_engineering import PromptEngineer
from .adaptive_scoring import AdaptiveScoring
from data.database import get_database_session
from data.ai_models import LeadDiscoverySession, DiscoveredLead, LeadDiscoveryMetric

logger = logging.getLogger(__name__)

class LeadDiscoveryAgent:
    """
    Main agent for discovering leads using ICP profiles
    """
    
    def __init__(self):
        self.model_manager = MultiModelManager()
        self.icp_agent = AdvancedICPGenerationAgent()
        self.prompt_manager = PromptEngineer()
        self.adaptive_scoring = AdaptiveScoring()
        self.session_id = None
        
    async def discover_leads(self, icp_profile: Dict[str, Any], 
                           search_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Discover leads using ICP profile and search parameters
        
        Args:
            icp_profile: ICP profile data
            search_parameters: Search configuration
            
        Returns:
            Discovery results with leads and metrics
        """
        try:
            logger.info("Starting lead discovery process")
            
            # Create discovery session
            session = await self._create_discovery_session(icp_profile, search_parameters)
            self.session_id = session.id
            
            # Generate discovery prompts
            prompts = await self._generate_discovery_prompts(icp_profile, search_parameters)
            
            # Execute multi-source search
            leads = await self._execute_multi_source_search(icp_profile, search_parameters, prompts)
            
            # Validate and score leads
            validated_leads = await self._validate_and_score_leads(leads, icp_profile)
            
            # Update session with results
            await self._update_session_results(session, validated_leads)
            
            # Generate metrics
            metrics = await self._generate_discovery_metrics(session, validated_leads)
            
            logger.info(f"Lead discovery completed. Found {len(validated_leads)} validated leads")
            
            return {
                "session_id": str(session.id),
                "discovered_leads": validated_leads,
                "total_leads_found": len(leads),
                "validated_leads": len(validated_leads),
                "metrics": metrics,
                "status": "completed"
            }
            
        except Exception as e:
            logger.error(f"Error in lead discovery: {str(e)}")
            return {
                "session_id": str(self.session_id) if self.session_id else None,
                "error": str(e),
                "status": "failed"
            }
    
    async def _create_discovery_session(self, icp_profile: Dict[str, Any], 
                                      search_parameters: Dict[str, Any]) -> LeadDiscoverySession:
        """Create a new discovery session"""
        try:
            db_session = get_database_session()
            
            session = LeadDiscoverySession(
                icp_profile_id=icp_profile.get("id"),
                search_parameters=search_parameters,
                created_at=datetime.utcnow()
            )
            
            db_session.add(session)
            db_session.commit()
            db_session.refresh(session)
            
            logger.info(f"Created discovery session {session.id}")
            return session
            
        except Exception as e:
            logger.error(f"Error creating discovery session: {str(e)}")
            raise
    
    async def _generate_discovery_prompts(self, icp_profile: Dict[str, Any], 
                                        search_parameters: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate discovery prompts based on ICP profile"""
        try:
            # Use GPT-5 for prompt generation
            model_type = ModelType.GPT5
            
            # Create prompt for discovery strategy generation
            prompt_template = self.prompt_manager.get_template("lead_discovery")
            prompt = prompt_template.format(icp_profile=json.dumps(icp_profile, indent=2))
            
            # Generate prompts using GPT-5
            response = await self._call_model(model_type, prompt)
            
            # Parse response to extract search strategies
            prompts = self._parse_discovery_prompts(response)
            
            # Update session with generated prompts
            await self._update_session_prompts(prompts)
            
            return prompts
            
        except Exception as e:
            logger.error(f"Error generating discovery prompts: {str(e)}")
            # Return default prompts as fallback
            return self._get_default_prompts(icp_profile)
    
    async def _execute_multi_source_search(self, icp_profile: Dict[str, Any], 
                                         search_parameters: Dict[str, Any], 
                                         prompts: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """Execute multi-source lead search"""
        try:
            all_leads = []
            
            # Search web sources
            if search_parameters.get("sources", {}).get("web", True):
                web_leads = await self._search_web_sources(icp_profile, prompts.get("web", []))
                all_leads.extend(web_leads)
            
            # Search social media sources
            if search_parameters.get("sources", {}).get("social", True):
                social_leads = await self._search_social_sources(icp_profile, prompts.get("social", []))
                all_leads.extend(social_leads)
            
            # Search industry-specific sources
            if search_parameters.get("sources", {}).get("industry", True):
                industry_leads = await self._search_industry_sources(icp_profile, prompts.get("industry", []))
                all_leads.extend(industry_leads)
            
            # Deduplicate leads
            unique_leads = self._deduplicate_leads(all_leads)
            
            logger.info(f"Found {len(unique_leads)} unique leads from {len(all_leads)} total results")
            return unique_leads
            
        except Exception as e:
            logger.error(f"Error executing multi-source search: {str(e)}")
            return []
    
    async def _search_web_sources(self, icp_profile: Dict[str, Any], 
                                prompts: List[str]) -> List[Dict[str, Any]]:
        """Search web sources for leads"""
        try:
            # This will be implemented in the web search integration
            # For now, return empty list
            logger.info("Web search not yet implemented")
            return []
            
        except Exception as e:
            logger.error(f"Error searching web sources: {str(e)}")
            return []
    
    async def _search_social_sources(self, icp_profile: Dict[str, Any], 
                                   prompts: List[str]) -> List[Dict[str, Any]]:
        """Search social media sources for leads"""
        try:
            # This will be implemented in the social media integration
            # For now, return empty list
            logger.info("Social media search not yet implemented")
            return []
            
        except Exception as e:
            logger.error(f"Error searching social sources: {str(e)}")
            return []
    
    async def _search_industry_sources(self, icp_profile: Dict[str, Any], 
                                     prompts: List[str]) -> List[Dict[str, Any]]:
        """Search industry-specific sources for leads"""
        try:
            # This will be implemented with industry-specific integrations
            # For now, return empty list
            logger.info("Industry search not yet implemented")
            return []
            
        except Exception as e:
            logger.error(f"Error searching industry sources: {str(e)}")
            return []
    
    async def _validate_and_score_leads(self, leads: List[Dict[str, Any]], 
                                      icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Validate and score discovered leads"""
        try:
            validated_leads = []
            
            for lead in leads:
                # Score lead against ICP profile
                score = await self.adaptive_scoring.score_lead(lead, icp_profile)
                
                # Only include leads above threshold
                if score >= settings.LEAD_VALIDATION_THRESHOLD:
                    lead["validation_score"] = score
                    lead["is_validated"] = True
                    validated_leads.append(lead)
                    
                    # Store in database
                    await self._store_discovered_lead(lead)
            
            logger.info(f"Validated {len(validated_leads)} leads out of {len(leads)} total")
            return validated_leads
            
        except Exception as e:
            logger.error(f"Error validating leads: {str(e)}")
            return []
    
    async def _store_discovered_lead(self, lead: Dict[str, Any]):
        """Store discovered lead in database"""
        try:
            db_session = get_database_session()
            
            discovered_lead = DiscoveredLead(
                session_id=self.session_id,
                source=lead.get("source", "unknown"),
                raw_data=lead.get("raw_data", {}),
                processed_data=lead.get("processed_data", {}),
                validation_score=lead.get("validation_score", 0.0),
                is_validated=lead.get("is_validated", False),
                created_at=datetime.utcnow()
            )
            
            db_session.add(discovered_lead)
            db_session.commit()
            
        except Exception as e:
            logger.error(f"Error storing discovered lead: {str(e)}")
    
    async def _update_session_results(self, session: LeadDiscoverySession, 
                                    validated_leads: List[Dict[str, Any]]):
        """Update session with discovery results"""
        try:
            db_session = get_database_session()
            
            session.leads_found = len(validated_leads)
            session.leads_validated = len([l for l in validated_leads if l.get("is_validated", False)])
            
            db_session.commit()
            
        except Exception as e:
            logger.error(f"Error updating session results: {str(e)}")
    
    async def _generate_discovery_metrics(self, session: LeadDiscoverySession, 
                                        validated_leads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate discovery metrics"""
        try:
            metrics = {
                "total_leads_found": session.leads_found,
                "validated_leads": session.leads_validated,
                "validation_rate": session.leads_validated / session.leads_found if session.leads_found > 0 else 0,
                "average_validation_score": sum(l.get("validation_score", 0) for l in validated_leads) / len(validated_leads) if validated_leads else 0,
                "sources_used": list(set(l.get("source", "unknown") for l in validated_leads)),
                "discovery_time": (datetime.utcnow() - session.created_at).total_seconds()
            }
            
            # Store metrics in database
            await self._store_discovery_metrics(session.id, metrics)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error generating discovery metrics: {str(e)}")
            return {}
    
    async def _store_discovery_metrics(self, session_id: int, metrics: Dict[str, Any]):
        """Store discovery metrics in database"""
        try:
            db_session = get_database_session()
            
            for metric_name, metric_value in metrics.items():
                metric = LeadDiscoveryMetric(
                    session_id=session_id,
                    metric_name=metric_name,
                    metric_value=float(metric_value) if isinstance(metric_value, (int, float)) else None,
                    metric_data=metric_value if not isinstance(metric_value, (int, float)) else None,
                    recorded_at=datetime.utcnow()
                )
                
                db_session.add(metric)
            
            db_session.commit()
            
        except Exception as e:
            logger.error(f"Error storing discovery metrics: {str(e)}")
    
    async def _call_model(self, model_type: ModelType, prompt: str) -> str:
        """Call AI model with prompt"""
        try:
            # This is a placeholder - actual implementation would call the model
            # For now, return a mock response
            logger.info(f"Calling model {model_type.value} with prompt")
            return '{"web": ["Search for companies in tech industry"], "social": ["Find LinkedIn profiles"], "industry": ["Search industry databases"]}'
            
        except Exception as e:
            logger.error(f"Error calling model: {str(e)}")
            raise
    
    def _parse_discovery_prompts(self, response: str) -> Dict[str, List[str]]:
        """Parse discovery prompts from model response"""
        try:
            data = json.loads(response)
            return data
            
        except json.JSONDecodeError:
            logger.error("Failed to parse discovery prompts response")
            return self._get_default_prompts({})
    
    def _get_default_prompts(self, icp_profile: Dict[str, Any]) -> Dict[str, List[str]]:
        """Get default discovery prompts"""
        return {
            "web": [
                f"Find companies in {icp_profile.get('industry', 'technology')} industry",
                f"Search for {icp_profile.get('company_size', 'mid-size')} companies",
                f"Look for companies with {icp_profile.get('pain_points', ['growth challenges'])}"
            ],
            "social": [
                f"Find LinkedIn profiles of {icp_profile.get('decision_makers', ['CTOs'])}",
                f"Search for companies discussing {icp_profile.get('pain_points', ['scaling issues'])}"
            ],
            "industry": [
                f"Search industry databases for {icp_profile.get('industry', 'technology')} companies",
                f"Find companies with {icp_profile.get('budget_range', 'mid-market')} budget"
            ]
        }
    
    def _deduplicate_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate leads based on company name and domain"""
        try:
            seen = set()
            unique_leads = []
            
            for lead in leads:
                # Create a unique key based on company name and domain
                company_name = lead.get("company_name", "").lower().strip()
                domain = lead.get("domain", "").lower().strip()
                key = f"{company_name}|{domain}"
                
                if key not in seen and company_name:
                    seen.add(key)
                    unique_leads.append(lead)
            
            return unique_leads
            
        except Exception as e:
            logger.error(f"Error deduplicating leads: {str(e)}")
            return leads
    
    async def _update_session_prompts(self, prompts: Dict[str, List[str]]):
        """Update session with generated prompts"""
        try:
            if not self.session_id:
                return
                
            db_session = get_database_session()
            
            session = db_session.query(LeadDiscoverySession).filter(
                LeadDiscoverySession.id == self.session_id
            ).first()
            
            if session:
                session.prompts_generated = prompts
                db_session.commit()
                
        except Exception as e:
            logger.error(f"Error updating session prompts: {str(e)}")
    
    async def get_discovery_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """Get discovery session details"""
        try:
            db_session = get_database_session()
            
            session = db_session.query(LeadDiscoverySession).filter(
                LeadDiscoverySession.id == session_id
            ).first()
            
            if not session:
                return None
            
            # Get discovered leads
            leads = db_session.query(DiscoveredLead).filter(
                DiscoveredLead.session_id == session_id
            ).all()
            
            # Get metrics
            metrics = db_session.query(LeadDiscoveryMetric).filter(
                LeadDiscoveryMetric.session_id == session_id
            ).all()
            
            return {
                "session": {
                    "id": session.id,
                    "icp_profile_id": session.icp_profile_id,
                    "search_parameters": session.search_parameters,
                    "prompts_generated": session.prompts_generated,
                    "leads_found": session.leads_found,
                    "leads_validated": session.leads_validated,
                    "created_at": session.created_at.isoformat()
                },
                "leads": [
                    {
                        "id": lead.id,
                        "source": lead.source,
                        "validation_score": lead.validation_score,
                        "is_validated": lead.is_validated,
                        "created_at": lead.created_at.isoformat()
                    }
                    for lead in leads
                ],
                "metrics": {
                    metric.metric_name: metric.metric_value or metric.metric_data
                    for metric in metrics
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting discovery session: {str(e)}")
            return None
