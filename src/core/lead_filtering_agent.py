"""
Intelligent Lead Filtering Agent
Filters and scores leads based on ICP profiles and AI analysis
"""
import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import redis
from config import settings

logger = logging.getLogger(__name__)

class IntelligentLeadFilteringAgent:
    """
    Intelligent Lead Filtering Agent that scores and filters leads
    based on ICP profiles and AI analysis
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        
    async def filter_leads(self, leads: List[Dict[str, Any]], icp_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filter leads based on ICP profile
        
        Args:
            leads: List of lead dictionaries
            icp_profile: ICP profile to match against
            
        Returns:
            List of filtered and scored leads
        """
        try:
            logger.info(f"Filtering {len(leads)} leads against ICP profile")
            
            # Score each lead
            scored_leads = []
            for lead in leads:
                score = await self._score_lead(lead, icp_profile)
                lead_with_score = lead.copy()
                lead_with_score['ai_score'] = score
                lead_with_score['filtered_at'] = datetime.now().isoformat()
                scored_leads.append(lead_with_score)
            
            # Sort by score and filter
            scored_leads.sort(key=lambda x: x['ai_score'], reverse=True)
            filtered_leads = [lead for lead in scored_leads if lead['ai_score'] > 0.6]
            
            logger.info(f"Filtered to {len(filtered_leads)} high-quality leads")
            return filtered_leads
            
        except Exception as e:
            logger.error(f"Error filtering leads: {str(e)}")
            raise
    
    async def _score_lead(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """
        Score a single lead against ICP profile
        
        Args:
            lead: Lead dictionary
            icp_profile: ICP profile to match against
            
        Returns:
            Score between 0 and 1
        """
        try:
            # Calculate different scoring components
            demographic_score = self._calculate_demographic_score(lead, icp_profile)
            behavioral_score = self._calculate_behavioral_score(lead, icp_profile)
            pain_point_score = self._calculate_pain_point_score(lead, icp_profile)
            text_similarity_score = self._calculate_text_similarity_score(lead, icp_profile)
            
            # Weighted combination
            weights = {
                'demographic': 0.3,
                'behavioral': 0.25,
                'pain_points': 0.25,
                'text_similarity': 0.2
            }
            
            total_score = (
                weights['demographic'] * demographic_score +
                weights['behavioral'] * behavioral_score +
                weights['pain_points'] * pain_point_score +
                weights['text_similarity'] * text_similarity_score
            )
            
            return min(1.0, max(0.0, total_score))
            
        except Exception as e:
            logger.error(f"Error scoring lead: {str(e)}")
            return 0.0
    
    def _calculate_demographic_score(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate demographic matching score"""
        score = 0.0
        total_checks = 0
        
        # Company size matching
        if 'target_demographics' in icp_profile and 'company_size' in icp_profile['target_demographics']:
            target_size = icp_profile['target_demographics']['company_size']
            lead_size = lead.get('company_size', '')
            if self._size_matches(target_size, lead_size):
                score += 1.0
            total_checks += 1
        
        # Industry matching
        if 'target_demographics' in icp_profile and 'industry' in icp_profile['target_demographics']:
            target_industry = icp_profile['target_demographics']['industry']
            lead_industry = lead.get('industry', '')
            if self._industry_matches(target_industry, lead_industry):
                score += 1.0
            total_checks += 1
        
        # Location matching
        if 'target_demographics' in icp_profile and 'location' in icp_profile['target_demographics']:
            target_location = icp_profile['target_demographics']['location']
            lead_location = lead.get('location', '')
            if self._location_matches(target_location, lead_location):
                score += 1.0
            total_checks += 1
        
        return score / total_checks if total_checks > 0 else 0.5
    
    def _calculate_behavioral_score(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate behavioral matching score"""
        if 'behavioral_patterns' not in icp_profile:
            return 0.5
        
        score = 0.0
        total_checks = 0
        
        # Check for behavioral indicators in lead data
        behavioral_indicators = [
            'website_visits', 'email_opens', 'content_downloads',
            'social_media_engagement', 'event_attendance'
        ]
        
        for indicator in behavioral_indicators:
            if indicator in lead and lead[indicator]:
                score += 0.2
            total_checks += 1
        
        return min(1.0, score)
    
    def _calculate_pain_point_score(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate pain point matching score"""
        if 'pain_points' not in icp_profile:
            return 0.5
        
        # Extract pain points from ICP
        icp_pain_points = icp_profile['pain_points']
        if isinstance(icp_pain_points, str):
            icp_pain_points = [icp_pain_points]
        
        # Check if lead mentions similar pain points
        lead_text = ' '.join([
            str(lead.get('description', '')),
            str(lead.get('challenges', '')),
            str(lead.get('needs', ''))
        ]).lower()
        
        if not lead_text:
            return 0.5
        
        # Calculate similarity
        pain_point_text = ' '.join(icp_pain_points).lower()
        similarity = self._calculate_text_similarity(lead_text, pain_point_text)
        
        return similarity
    
    def _calculate_text_similarity_score(self, lead: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate text similarity score"""
        # Combine lead text
        lead_text = ' '.join([
            str(lead.get('description', '')),
            str(lead.get('company_name', '')),
            str(lead.get('industry', ''))
        ])
        
        # Combine ICP text
        icp_text = ' '.join([
            str(icp_profile.get('target_demographics', {})),
            str(icp_profile.get('psychographics', {})),
            str(icp_profile.get('pain_points', {}))
        ])
        
        if not lead_text or not icp_text:
            return 0.5
        
        return self._calculate_text_similarity(lead_text, icp_text)
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using sentence transformers"""
        try:
            embeddings = self.sentence_model.encode([text1, text2])
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return float(similarity)
        except Exception as e:
            logger.error(f"Error calculating text similarity: {str(e)}")
            return 0.5
    
    def _size_matches(self, target_size: str, lead_size: str) -> bool:
        """Check if company sizes match"""
        if not target_size or not lead_size:
            return False
        
        # Simple size matching logic
        size_mapping = {
            'startup': ['startup', 'small', '1-10', '1-50'],
            'small': ['small', 'startup', '1-50', '1-100'],
            'medium': ['medium', 'mid', '50-500', '100-1000'],
            'large': ['large', 'enterprise', '500+', '1000+']
        }
        
        target_sizes = size_mapping.get(target_size.lower(), [target_size.lower()])
        lead_size_lower = lead_size.lower()
        
        return any(size in lead_size_lower for size in target_sizes)
    
    def _industry_matches(self, target_industry: str, lead_industry: str) -> bool:
        """Check if industries match"""
        if not target_industry or not lead_industry:
            return False
        
        # Simple industry matching
        return target_industry.lower() in lead_industry.lower() or lead_industry.lower() in target_industry.lower()
    
    def _location_matches(self, target_location: str, lead_location: str) -> bool:
        """Check if locations match"""
        if not target_location or not lead_location:
            return False
        
        # Simple location matching
        return target_location.lower() in lead_location.lower() or lead_location.lower() in target_location.lower()
    
    async def get_lead_insights(self, leads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get insights about the lead dataset"""
        try:
            total_leads = len(leads)
            scored_leads = [lead for lead in leads if 'ai_score' in lead]
            
            if not scored_leads:
                return {"message": "No scored leads available"}
            
            scores = [lead['ai_score'] for lead in scored_leads]
            
            insights = {
                "total_leads": total_leads,
                "scored_leads": len(scored_leads),
                "average_score": np.mean(scores),
                "median_score": np.median(scores),
                "high_quality_leads": len([s for s in scores if s > 0.8]),
                "medium_quality_leads": len([s for s in scores if 0.6 <= s <= 0.8]),
                "low_quality_leads": len([s for s in scores if s < 0.6]),
                "score_distribution": {
                    "min": min(scores),
                    "max": max(scores),
                    "std": np.std(scores)
                }
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Error getting lead insights: {str(e)}")
            return {"error": str(e)}
    
    async def batch_filter_leads(self, leads: List[Dict[str, Any]], icp_profiles: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Filter leads against multiple ICP profiles"""
        results = {}
        
        for i, icp_profile in enumerate(icp_profiles):
            profile_name = icp_profile.get('name', f'ICP_{i+1}')
            filtered_leads = await self.filter_leads(leads, icp_profile)
            results[profile_name] = filtered_leads
        
        return results
