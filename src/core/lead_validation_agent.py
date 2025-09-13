"""
Lead Validation Agent
Validates and scores discovered leads against ICP criteria
"""
import logging
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
from config import settings
from .adaptive_scoring import AdaptiveScoring
from .multi_model_manager import ModelType

logger = logging.getLogger(__name__)

class LeadValidationAgent:
    """
    Validates and scores discovered leads against ICP criteria
    """
    
    def __init__(self):
        self.adaptive_scoring = AdaptiveScoring()
        self.validation_rules = self._initialize_validation_rules()
        self.scoring_weights = self._initialize_scoring_weights()
        
    async def validate_and_score(self, leads: List[Dict[str, Any]], 
                               icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Validate and score leads against ICP profile
        
        Args:
            leads: List of discovered leads
            icp_profile: ICP profile for validation
            
        Returns:
            List of validated and scored leads
        """
        try:
            logger.info(f"Validating {len(leads)} leads against ICP profile")
            
            validated_leads = []
            
            for lead in leads:
                # Score lead against ICP
                score = await self._score_against_icp(lead, icp_profile)
                
                # Verify contact information
                contact_verified = await self._verify_contact_information(lead)
                
                # Enrich lead data
                enriched_lead = await self._enrich_lead_data(lead, icp_profile)
                
                # Apply validation rules
                validation_result = self._apply_validation_rules(enriched_lead, icp_profile)
                
                # Create validated lead
                validated_lead = {
                    **enriched_lead,
                    "validation_score": score,
                    "contact_verified": contact_verified,
                    "validation_result": validation_result,
                    "is_validated": validation_result["is_valid"],
                    "validation_timestamp": datetime.utcnow().isoformat(),
                    "validation_metadata": {
                        "scoring_breakdown": validation_result.get("scoring_breakdown", {}),
                        "validation_issues": validation_result.get("issues", []),
                        "validation_suggestions": validation_result.get("suggestions", [])
                    }
                }
                
                validated_leads.append(validated_lead)
            
            # Filter high-quality leads
            high_quality_leads = self._filter_high_quality_leads(validated_leads)
            
            logger.info(f"Validated {len(validated_leads)} leads, {len(high_quality_leads)} high-quality")
            return high_quality_leads
            
        except Exception as e:
            logger.error(f"Error validating leads: {str(e)}")
            return []
    
    async def _score_against_icp(self, lead: Dict[str, Any], 
                               icp_profile: Dict[str, Any]) -> float:
        """Score lead against ICP profile"""
        try:
            # Use adaptive scoring system
            score = await self.adaptive_scoring.score_lead(lead, icp_profile)
            
            # Apply additional ICP-specific scoring
            icp_score = self._calculate_icp_score(lead, icp_profile)
            
            # Combine scores
            final_score = (score + icp_score) / 2
            
            return min(max(final_score, 0.0), 1.0)  # Clamp between 0 and 1
            
        except Exception as e:
            logger.error(f"Error scoring lead against ICP: {str(e)}")
            return 0.0
    
    def _calculate_icp_score(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate ICP-specific score"""
        try:
            score = 0.0
            total_weight = 0.0
            
            # Company size match
            if "company_size" in lead and "company_size" in icp_profile:
                size_match = self._calculate_size_match(lead["company_size"], icp_profile["company_size"])
                score += size_match * self.scoring_weights["company_size"]
                total_weight += self.scoring_weights["company_size"]
            
            # Industry match
            if "industry" in lead and "industry" in icp_profile:
                industry_match = self._calculate_industry_match(lead["industry"], icp_profile["industry"])
                score += industry_match * self.scoring_weights["industry"]
                total_weight += self.scoring_weights["industry"]
            
            # Location match
            if "location" in lead and "location" in icp_profile:
                location_match = self._calculate_location_match(lead["location"], icp_profile["location"])
                score += location_match * self.scoring_weights["location"]
                total_weight += self.scoring_weights["location"]
            
            # Pain point relevance
            if "pain_points" in icp_profile:
                pain_point_match = self._calculate_pain_point_match(lead, icp_profile["pain_points"])
                score += pain_point_match * self.scoring_weights["pain_points"]
                total_weight += self.scoring_weights["pain_points"]
            
            # Decision maker availability
            if "key_contacts" in lead and "decision_makers" in icp_profile:
                decision_maker_match = self._calculate_decision_maker_match(
                    lead["key_contacts"], icp_profile["decision_makers"]
                )
                score += decision_maker_match * self.scoring_weights["decision_makers"]
                total_weight += self.scoring_weights["decision_makers"]
            
            # Technology stack match
            if "technology_stack" in lead and "technology_stack" in icp_profile:
                tech_match = self._calculate_technology_match(
                    lead["technology_stack"], icp_profile["technology_stack"]
                )
                score += tech_match * self.scoring_weights["technology"]
                total_weight += self.scoring_weights["technology"]
            
            return score / total_weight if total_weight > 0 else 0.0
            
        except Exception as e:
            logger.error(f"Error calculating ICP score: {str(e)}")
            return 0.0
    
    def _calculate_size_match(self, lead_size: str, icp_size: str) -> float:
        """Calculate company size match score"""
        try:
            size_mapping = {
                "startup": 1,
                "small": 2,
                "mid-size": 3,
                "medium": 3,
                "large": 4,
                "enterprise": 5
            }
            
            lead_size_num = size_mapping.get(lead_size.lower(), 3)
            icp_size_num = size_mapping.get(icp_size.lower(), 3)
            
            # Calculate similarity (closer numbers = higher score)
            diff = abs(lead_size_num - icp_size_num)
            return max(0.0, 1.0 - (diff / 4.0))
            
        except Exception as e:
            logger.error(f"Error calculating size match: {str(e)}")
            return 0.5
    
    def _calculate_industry_match(self, lead_industry: str, icp_industry: str) -> float:
        """Calculate industry match score"""
        try:
            lead_industry_lower = lead_industry.lower()
            icp_industry_lower = icp_industry.lower()
            
            # Exact match
            if lead_industry_lower == icp_industry_lower:
                return 1.0
            
            # Partial match
            if icp_industry_lower in lead_industry_lower or lead_industry_lower in icp_industry_lower:
                return 0.8
            
            # Related industries
            related_industries = {
                "technology": ["software", "tech", "saas", "fintech", "healthtech"],
                "software": ["technology", "tech", "saas", "fintech", "healthtech"],
                "saas": ["software", "technology", "tech", "cloud"],
                "fintech": ["financial", "banking", "technology", "software"],
                "healthcare": ["medical", "health", "pharmaceutical", "biotech"]
            }
            
            for industry, related in related_industries.items():
                if (icp_industry_lower == industry and lead_industry_lower in related) or \
                   (lead_industry_lower == industry and icp_industry_lower in related):
                    return 0.6
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Error calculating industry match: {str(e)}")
            return 0.5
    
    def _calculate_location_match(self, lead_location: str, icp_location: str) -> float:
        """Calculate location match score"""
        try:
            if not lead_location or not icp_location:
                return 0.5
            
            lead_location_lower = lead_location.lower()
            icp_location_lower = icp_location.lower()
            
            # Exact match
            if lead_location_lower == icp_location_lower:
                return 1.0
            
            # City match (extract city from full location)
            lead_city = lead_location_lower.split(",")[0].strip()
            icp_city = icp_location_lower.split(",")[0].strip()
            
            if lead_city == icp_city:
                return 0.9
            
            # State/region match
            if "," in lead_location and "," in icp_location:
                lead_state = lead_location_lower.split(",")[1].strip()
                icp_state = icp_location_lower.split(",")[1].strip()
                
                if lead_state == icp_state:
                    return 0.7
            
            # Country match
            if "," in lead_location and "," in icp_location:
                lead_country = lead_location_lower.split(",")[-1].strip()
                icp_country = icp_location_lower.split(",")[-1].strip()
                
                if lead_country == icp_country:
                    return 0.5
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Error calculating location match: {str(e)}")
            return 0.5
    
    def _calculate_pain_point_match(self, lead: Dict[str, Any], icp_pain_points: List[str]) -> float:
        """Calculate pain point match score"""
        try:
            if not icp_pain_points:
                return 0.5
            
            # Extract pain point indicators from lead
            lead_text = " ".join([
                str(lead.get("description", "")),
                str(lead.get("company_name", "")),
                str(lead.get("industry", "")),
                str(lead.get("key_contacts", ""))
            ]).lower()
            
            # Check for pain point mentions
            matches = 0
            for pain_point in icp_pain_points:
                if pain_point.lower() in lead_text:
                    matches += 1
            
            return matches / len(icp_pain_points)
            
        except Exception as e:
            logger.error(f"Error calculating pain point match: {str(e)}")
            return 0.5
    
    def _calculate_decision_maker_match(self, lead_contacts: List[str], icp_decision_makers: List[str]) -> float:
        """Calculate decision maker match score"""
        try:
            if not lead_contacts or not icp_decision_makers:
                return 0.5
            
            lead_contacts_lower = [contact.lower() for contact in lead_contacts]
            icp_decision_makers_lower = [dm.lower() for dm in icp_decision_makers]
            
            matches = 0
            for contact in lead_contacts_lower:
                for decision_maker in icp_decision_makers_lower:
                    if decision_maker in contact or contact in decision_maker:
                        matches += 1
                        break
            
            return matches / len(icp_decision_makers)
            
        except Exception as e:
            logger.error(f"Error calculating decision maker match: {str(e)}")
            return 0.5
    
    def _calculate_technology_match(self, lead_tech: List[str], icp_tech: List[str]) -> float:
        """Calculate technology stack match score"""
        try:
            if not lead_tech or not icp_tech:
                return 0.5
            
            lead_tech_lower = [tech.lower() for tech in lead_tech]
            icp_tech_lower = [tech.lower() for tech in icp_tech]
            
            matches = 0
            for tech in icp_tech_lower:
                if tech in lead_tech_lower:
                    matches += 1
            
            return matches / len(icp_tech)
            
        except Exception as e:
            logger.error(f"Error calculating technology match: {str(e)}")
            return 0.5
    
    async def _verify_contact_information(self, lead: Dict[str, Any]) -> bool:
        """Verify contact information availability"""
        try:
            # Check for essential contact information
            has_company_name = bool(lead.get("company_name"))
            has_website = bool(lead.get("website"))
            has_contacts = bool(lead.get("key_contacts"))
            
            # Basic verification (can be enhanced with actual verification)
            return has_company_name and (has_website or has_contacts)
            
        except Exception as e:
            logger.error(f"Error verifying contact information: {str(e)}")
            return False
    
    async def _enrich_lead_data(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich lead data with additional information"""
        try:
            enriched_lead = lead.copy()
            
            # Add enrichment metadata
            enriched_lead["enrichment_timestamp"] = datetime.utcnow().isoformat()
            enriched_lead["enrichment_source"] = "lead_validation_agent"
            
            # Add ICP context
            enriched_lead["icp_context"] = {
                "target_industry": icp_profile.get("industry"),
                "target_size": icp_profile.get("company_size"),
                "target_location": icp_profile.get("location"),
                "target_pain_points": icp_profile.get("pain_points", [])
            }
            
            # Add quality indicators
            enriched_lead["quality_indicators"] = {
                "has_website": bool(lead.get("website")),
                "has_contacts": bool(lead.get("key_contacts")),
                "has_description": bool(lead.get("description")),
                "has_location": bool(lead.get("location")),
                "has_industry": bool(lead.get("industry"))
            }
            
            return enriched_lead
            
        except Exception as e:
            logger.error(f"Error enriching lead data: {str(e)}")
            return lead
    
    def _apply_validation_rules(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Apply validation rules to lead"""
        try:
            validation_result = {
                "is_valid": True,
                "score": 0.0,
                "issues": [],
                "suggestions": [],
                "scoring_breakdown": {}
            }
            
            # Apply validation rules
            for rule_name, rule_func in self.validation_rules.items():
                rule_result = rule_func(lead, icp_profile)
                validation_result["scoring_breakdown"][rule_name] = rule_result["score"]
                
                if not rule_result["passed"]:
                    validation_result["is_valid"] = False
                    validation_result["issues"].extend(rule_result["issues"])
                
                validation_result["suggestions"].extend(rule_result["suggestions"])
            
            # Calculate overall score
            scores = list(validation_result["scoring_breakdown"].values())
            validation_result["score"] = sum(scores) / len(scores) if scores else 0.0
            
            # Apply threshold
            if validation_result["score"] < settings.LEAD_VALIDATION_THRESHOLD:
                validation_result["is_valid"] = False
                validation_result["issues"].append(f"Score below threshold ({settings.LEAD_VALIDATION_THRESHOLD})")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error applying validation rules: {str(e)}")
            return {
                "is_valid": False,
                "score": 0.0,
                "issues": [str(e)],
                "suggestions": [],
                "scoring_breakdown": {}
            }
    
    def _filter_high_quality_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter high-quality leads"""
        try:
            high_quality = []
            
            for lead in leads:
                # Check validation score
                if lead.get("validation_score", 0) >= settings.LEAD_VALIDATION_THRESHOLD:
                    # Check contact verification
                    if lead.get("contact_verified", False):
                        # Check validation result
                        if lead.get("validation_result", {}).get("is_valid", False):
                            high_quality.append(lead)
            
            return high_quality
            
        except Exception as e:
            logger.error(f"Error filtering high-quality leads: {str(e)}")
            return leads
    
    def _initialize_validation_rules(self) -> Dict[str, callable]:
        """Initialize validation rules"""
        return {
            "company_name_required": self._rule_company_name_required,
            "industry_match": self._rule_industry_match,
            "size_match": self._rule_size_match,
            "contact_availability": self._rule_contact_availability,
            "website_availability": self._rule_website_availability,
            "location_match": self._rule_location_match
        }
    
    def _initialize_scoring_weights(self) -> Dict[str, float]:
        """Initialize scoring weights"""
        return {
            "company_size": 0.2,
            "industry": 0.25,
            "location": 0.15,
            "pain_points": 0.2,
            "decision_makers": 0.15,
            "technology": 0.05
        }
    
    def _rule_company_name_required(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Company name is required"""
        has_name = bool(lead.get("company_name"))
        return {
            "passed": has_name,
            "score": 1.0 if has_name else 0.0,
            "issues": [] if has_name else ["Company name is required"],
            "suggestions": [] if has_name else ["Add company name to lead data"]
        }
    
    def _rule_industry_match(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Industry should match ICP"""
        lead_industry = lead.get("industry", "").lower()
        icp_industry = icp_profile.get("industry", "").lower()
        
        if not lead_industry or not icp_industry:
            return {
                "passed": True,
                "score": 0.5,
                "issues": [],
                "suggestions": []
            }
        
        match = self._calculate_industry_match(lead_industry, icp_industry)
        return {
            "passed": match >= 0.5,
            "score": match,
            "issues": [] if match >= 0.5 else [f"Industry mismatch: {lead_industry} vs {icp_industry}"],
            "suggestions": [] if match >= 0.5 else ["Look for leads in the target industry"]
        }
    
    def _rule_size_match(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Company size should match ICP"""
        lead_size = lead.get("company_size", "").lower()
        icp_size = icp_profile.get("company_size", "").lower()
        
        if not lead_size or not icp_size:
            return {
                "passed": True,
                "score": 0.5,
                "issues": [],
                "suggestions": []
            }
        
        match = self._calculate_size_match(lead_size, icp_size)
        return {
            "passed": match >= 0.5,
            "score": match,
            "issues": [] if match >= 0.5 else [f"Size mismatch: {lead_size} vs {icp_size}"],
            "suggestions": [] if match >= 0.5 else ["Look for leads matching target company size"]
        }
    
    def _rule_contact_availability(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Contact information should be available"""
        has_contacts = bool(lead.get("key_contacts"))
        return {
            "passed": has_contacts,
            "score": 1.0 if has_contacts else 0.0,
            "issues": [] if has_contacts else ["No contact information available"],
            "suggestions": [] if has_contacts else ["Try to find contact information for this lead"]
        }
    
    def _rule_website_availability(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Website should be available"""
        has_website = bool(lead.get("website"))
        return {
            "passed": has_website,
            "score": 1.0 if has_website else 0.0,
            "issues": [] if has_website else ["No website information available"],
            "suggestions": [] if has_website else ["Try to find website for this lead"]
        }
    
    def _rule_location_match(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Rule: Location should match ICP preferences"""
        lead_location = lead.get("location", "").lower()
        icp_location = icp_profile.get("location", "").lower()
        
        if not lead_location or not icp_location:
            return {
                "passed": True,
                "score": 0.5,
                "issues": [],
                "suggestions": []
            }
        
        match = self._calculate_location_match(lead_location, icp_location)
        return {
            "passed": match >= 0.3,  # More lenient for location
            "score": match,
            "issues": [] if match >= 0.3 else [f"Location mismatch: {lead_location} vs {icp_location}"],
            "suggestions": [] if match >= 0.3 else ["Consider expanding location criteria"]
        }
