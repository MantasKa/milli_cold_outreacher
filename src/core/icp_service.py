"""ICP (Ideal Customer Profile) service for managing ICP operations."""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from loguru import logger

from src.data.database import db_manager
from src.data.models import ICPProfile, Lead, User
from src.core.ai_icp_service import ai_icp_service


class ICPService:
    """Service class for ICP-related operations."""
    
    def __init__(self):
        self.db_manager = db_manager
    
    def create_icp_profile(self, user_id: int, icp_data: Dict) -> Optional[ICPProfile]:
        """Create a new ICP profile."""
        try:
            with self.db_manager.get_session() as session:
                icp_profile = ICPProfile(
                    user_id=user_id,
                    name=icp_data['name'],
                    industry=icp_data['industry'],
                    company_size_min=icp_data.get('company_size_min'),
                    company_size_max=icp_data.get('company_size_max'),
                    locations=icp_data.get('locations', []),
                    job_titles=icp_data.get('job_titles', []),
                    pain_points=icp_data.get('pain_points', []),
                    budget_range=icp_data.get('budget_range'),
                    technology_stack=icp_data.get('technology_stack', [])
                )
                
                session.add(icp_profile)
                session.commit()
                session.refresh(icp_profile)
                
                logger.info(f"Created ICP profile: {icp_data['name']} for user {user_id}")
                return icp_profile
                
        except Exception as e:
            logger.error(f"Error creating ICP profile: {e}")
            return None
    
    def get_user_icp_profiles(self, user_id: int) -> List[ICPProfile]:
        """Get all ICP profiles for a user."""
        try:
            with self.db_manager.get_session() as session:
                profiles = session.query(ICPProfile).filter(
                    ICPProfile.user_id == user_id
                ).order_by(ICPProfile.created_at.desc()).all()
                
                return profiles
        except Exception as e:
            logger.error(f"Error fetching ICP profiles for user {user_id}: {e}")
            return []
    
    def get_icp_profile(self, profile_id: int, user_id: int) -> Optional[ICPProfile]:
        """Get a specific ICP profile by ID."""
        try:
            with self.db_manager.get_session() as session:
                profile = session.query(ICPProfile).filter(
                    ICPProfile.id == profile_id,
                    ICPProfile.user_id == user_id
                ).first()
                
                return profile
        except Exception as e:
            logger.error(f"Error fetching ICP profile {profile_id}: {e}")
            return None
    
    def update_icp_profile(self, profile_id: int, user_id: int, icp_data: Dict) -> bool:
        """Update an existing ICP profile."""
        try:
            with self.db_manager.get_session() as session:
                profile = session.query(ICPProfile).filter(
                    ICPProfile.id == profile_id,
                    ICPProfile.user_id == user_id
                ).first()
                
                if not profile:
                    return False
                
                # Update fields
                for key, value in icp_data.items():
                    if hasattr(profile, key):
                        setattr(profile, key, value)
                
                profile.updated_at = datetime.utcnow()
                session.commit()
                
                logger.info(f"Updated ICP profile: {profile_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error updating ICP profile {profile_id}: {e}")
            return False
    
    def delete_icp_profile(self, profile_id: int, user_id: int) -> bool:
        """Delete an ICP profile."""
        try:
            with self.db_manager.get_session() as session:
                profile = session.query(ICPProfile).filter(
                    ICPProfile.id == profile_id,
                    ICPProfile.user_id == user_id
                ).first()
                
                if not profile:
                    return False
                
                session.delete(profile)
                session.commit()
                
                logger.info(f"Deleted ICP profile: {profile_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting ICP profile {profile_id}: {e}")
            return False
    
    def calculate_lead_icp_score(self, lead: Lead, icp_profile: ICPProfile) -> float:
        """Calculate how well a lead matches an ICP profile using traditional scoring."""
        score = 0.0
        max_score = 0.0
        
        # Industry match (30% weight)
        if lead.industry and icp_profile.industry:
            max_score += 30
            if lead.industry.lower() == icp_profile.industry.lower():
                score += 30
            elif lead.industry.lower() in icp_profile.industry.lower():
                score += 20
        
        # Company size match (25% weight)
        if (lead.company_size and 
            icp_profile.company_size_min and 
            icp_profile.company_size_max):
            
            max_score += 25
            company_size = lead.company_size
            min_size = icp_profile.company_size_min
            max_size = icp_profile.company_size_max
            
            if min_size <= company_size <= max_size:
                score += 25
            elif company_size < min_size:
                # Partial score based on how close
                score += 15 * (company_size / min_size)
            elif company_size > max_size:
                # Partial score based on how close
                score += 15 * (max_size / company_size)
        
        # Job title match (20% weight)
        if lead.job_title and icp_profile.job_titles:
            max_score += 20
            lead_title = lead.job_title.lower()
            for icp_title in icp_profile.job_titles:
                if icp_title.lower() in lead_title or lead_title in icp_title.lower():
                    score += 20
                    break
            else:
                # Partial match for similar titles
                for icp_title in icp_profile.job_titles:
                    if any(word in lead_title for word in icp_title.lower().split()):
                        score += 10
                        break
        
        # Location match (15% weight)
        if lead.location and icp_profile.locations:
            max_score += 15
            lead_location = lead.location.lower()
            for icp_location in icp_profile.locations:
                if icp_location.lower() in lead_location or lead_location in icp_location.lower():
                    score += 15
                    break
        
        # Technology stack match (10% weight)
        if (hasattr(lead, 'additional_data') and lead.additional_data and 
            lead.additional_data.get('technology_stack') and 
            icp_profile.technology_stack):
            
            max_score += 10
            lead_tech = [tech.lower() for tech in lead.additional_data['technology_stack']]
            icp_tech = [tech.lower() for tech in icp_profile.technology_stack]
            
            matches = len(set(lead_tech) & set(icp_tech))
            if matches > 0:
                score += min(10, matches * 5)
        
        # Calculate final score as percentage
        if max_score > 0:
            return round((score / max_score) * 100, 2)
        else:
            return 0.0
    
    def calculate_ai_enhanced_lead_score(self, lead: Lead, icp_profile: ICPProfile) -> Dict:
        """Calculate AI-enhanced lead score with detailed analysis."""
        try:
            # Get traditional score
            traditional_score = self.calculate_lead_icp_score(lead, icp_profile)
            
            # Prepare data for AI analysis
            lead_data = {
                "name": lead.name,
                "company": lead.company,
                "industry": lead.industry,
                "job_title": lead.job_title,
                "location": lead.location,
                "company_size": lead.company_size,
                "email": lead.email,
                "phone": lead.phone,
                "additional_data": lead.additional_data or {}
            }
            
            icp_data = {
                "name": icp_profile.name,
                "industry": icp_profile.industry,
                "company_size_min": icp_profile.company_size_min,
                "company_size_max": icp_profile.company_size_max,
                "locations": icp_profile.locations or [],
                "job_titles": icp_profile.job_titles or [],
                "pain_points": icp_profile.pain_points or [],
                "budget_range": icp_profile.budget_range,
                "technology_stack": icp_profile.technology_stack or []
            }
            
            # Get AI prediction
            ai_prediction = ai_icp_service.predict_lead_success_probability(lead_data, icp_data)
            
            # Combine traditional and AI scores
            ai_score = ai_prediction.get("probability", 0)
            combined_score = (traditional_score * 0.6) + (ai_score * 0.4)
            
            return {
                "traditional_score": traditional_score,
                "ai_score": ai_score,
                "combined_score": round(combined_score, 2),
                "confidence": ai_prediction.get("confidence", 0),
                "matching_factors": ai_prediction.get("matching_factors", []),
                "concerns": ai_prediction.get("concerns", []),
                "next_steps": ai_prediction.get("next_steps", []),
                "ai_analysis": ai_prediction
            }
            
        except Exception as e:
            logger.error(f"Error calculating AI-enhanced lead score: {e}")
            # Fallback to traditional scoring
            traditional_score = self.calculate_lead_icp_score(lead, icp_profile)
            return {
                "traditional_score": traditional_score,
                "ai_score": 0,
                "combined_score": traditional_score,
                "confidence": 0,
                "matching_factors": [],
                "concerns": [],
                "next_steps": [],
                "ai_analysis": {}
            }
    
    def score_leads_for_icp(self, user_id: int, icp_profile_id: int) -> List[Tuple[Lead, float]]:
        """Score all leads for a specific ICP profile."""
        try:
            with self.db_manager.get_session() as session:
                # Get the ICP profile
                icp_profile = session.query(ICPProfile).filter(
                    ICPProfile.id == icp_profile_id,
                    ICPProfile.user_id == user_id
                ).first()
                
                if not icp_profile:
                    return []
                
                # Get all leads for the user
                leads = session.query(Lead).filter(Lead.user_id == user_id).all()
                
                # Score each lead
                scored_leads = []
                for lead in leads:
                    score = self.calculate_lead_icp_score(lead, icp_profile)
                    scored_leads.append((lead, score))
                    
                    # Update the lead's ICP score
                    lead.icp_score = score
                    lead.updated_at = datetime.utcnow()
                
                session.commit()
                
                # Sort by score (highest first)
                scored_leads.sort(key=lambda x: x[1], reverse=True)
                
                return scored_leads
                
        except Exception as e:
            logger.error(f"Error scoring leads for ICP profile {icp_profile_id}: {e}")
            return []
    
    def get_icp_analytics(self, user_id: int, icp_profile_id: int) -> Dict:
        """Get analytics for an ICP profile."""
        try:
            with self.db_manager.get_session() as session:
                # Get the ICP profile
                icp_profile = session.query(ICPProfile).filter(
                    ICPProfile.id == icp_profile_id,
                    ICPProfile.user_id == user_id
                ).first()
                
                if not icp_profile:
                    return {}
                
                # Get leads associated with this ICP profile
                leads = session.query(Lead).filter(
                    Lead.icp_profile_id == icp_profile_id
                ).all()
                
                if not leads:
                    return {
                        "total_leads": 0,
                        "average_icp_score": 0,
                        "high_score_leads": 0,
                        "medium_score_leads": 0,
                        "low_score_leads": 0,
                        "response_rate": 0,
                        "meeting_rate": 0
                    }
                
                # Calculate analytics
                total_leads = len(leads)
                icp_scores = [lead.icp_score for lead in leads if lead.icp_score is not None]
                average_icp_score = sum(icp_scores) / len(icp_scores) if icp_scores else 0
                
                high_score_leads = len([lead for lead in leads if lead.icp_score and lead.icp_score >= 80])
                medium_score_leads = len([lead for lead in leads if lead.icp_score and 50 <= lead.icp_score < 80])
                low_score_leads = len([lead for lead in leads if lead.icp_score and lead.icp_score < 50])
                
                responded_leads = len([lead for lead in leads if lead.status in ['responded', 'booked']])
                response_rate = (responded_leads / total_leads * 100) if total_leads > 0 else 0
                
                booked_leads = len([lead for lead in leads if lead.status == 'booked'])
                meeting_rate = (booked_leads / total_leads * 100) if total_leads > 0 else 0
                
                return {
                    "total_leads": total_leads,
                    "average_icp_score": round(average_icp_score, 2),
                    "high_score_leads": high_score_leads,
                    "medium_score_leads": medium_score_leads,
                    "low_score_leads": low_score_leads,
                    "response_rate": round(response_rate, 2),
                    "meeting_rate": round(meeting_rate, 2)
                }
                
        except Exception as e:
            logger.error(f"Error getting ICP analytics for profile {icp_profile_id}: {e}")
            return {}
    
    def validate_icp_data(self, icp_data: Dict) -> Tuple[bool, List[str]]:
        """Validate ICP profile data."""
        errors = []
        
        # Required fields
        if not icp_data.get('name'):
            errors.append("Profile name is required")
        
        if not icp_data.get('industry'):
            errors.append("Industry is required")
        
        # Company size validation
        company_size_min = icp_data.get('company_size_min')
        company_size_max = icp_data.get('company_size_max')
        
        if company_size_min and company_size_max and company_size_min > company_size_max:
            errors.append("Minimum company size cannot be greater than maximum")
        
        # Job titles validation
        job_titles = icp_data.get('job_titles', [])
        if not job_titles:
            errors.append("At least one job title is required")
        
        # Pain points validation
        pain_points = icp_data.get('pain_points', [])
        if not pain_points:
            errors.append("At least one pain point is required")
        
        return len(errors) == 0, errors
    
    def _parse_company_size(self, size_str: str) -> Optional[int]:
        """Parse company size string to integer."""
        if not size_str:
            return None
        
        try:
            if size_str.endswith('+'):
                return int(size_str[:-1])
            elif '-' in size_str:
                return int(size_str.split('-')[0])
            else:
                return int(size_str)
        except ValueError:
            return None


# Global service instance
icp_service = ICPService()
