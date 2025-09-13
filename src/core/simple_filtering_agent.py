"""Simple Lead Filtering Agent for AI-powered lead analysis and scoring."""

from typing import Dict, List, Optional, Tuple
from loguru import logger

from src.core.ai_icp_service import ai_icp_service


class SimpleLeadFilteringAgent:
    """Simplified lead filtering agent for basic lead scoring and analysis."""
    
    def __init__(self):
        self.ai_service = ai_icp_service
        self.scoring_weights = self._get_default_scoring_weights()
    
    def generate_filtering_prompt(self, icp_data: Dict) -> str:
        """Generate filtering prompt using existing AI service."""
        try:
            return self.ai_service.generate_lead_filtering_prompt(icp_data)
        except Exception as e:
            logger.error(f"Error generating filtering prompt: {e}")
            return self._get_basic_filtering_prompt(icp_data)
    
    def score_lead(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Simple lead scoring based on ICP match."""
        try:
            # Get AI prediction
            prediction = self.ai_service.predict_lead_success_probability(lead_data, icp_data)
            
            # Calculate simple score
            simple_score = self._calculate_simple_score(lead_data, icp_data)
            
            # Combine AI prediction with simple scoring
            combined_score = self._combine_scores(simple_score, prediction.get('probability', 0))
            
            return {
                'score': combined_score,
                'simple_score': simple_score,
                'ai_probability': prediction.get('probability', 0),
                'confidence': prediction.get('confidence', 0.5),
                'matching_factors': prediction.get('matching_factors', []),
                'concerns': prediction.get('concerns', []),
                'recommendations': prediction.get('next_steps', []),
                'priority_level': self._get_priority_level(combined_score),
                'scoring_breakdown': self._get_scoring_breakdown(lead_data, icp_data)
            }
            
        except Exception as e:
            logger.error(f"Error scoring lead: {e}")
            return self._get_fallback_score(lead_data, icp_data)
    
    def _calculate_simple_score(self, lead_data: Dict, icp_data: Dict) -> int:
        """Simple scoring algorithm (0-100)."""
        score = 0
        breakdown = {}
        
        # Industry match (30 points)
        lead_industry = lead_data.get('industry', '').lower()
        target_industry = icp_data.get('industry', '').lower()
        
        if lead_industry == target_industry:
            score += 30
            breakdown['industry_match'] = 30
        elif lead_industry and target_industry and lead_industry in target_industry:
            score += 20
            breakdown['industry_match'] = 20
        else:
            breakdown['industry_match'] = 0
        
        # Company size match (20 points)
        company_size = lead_data.get('company_size', 0)
        min_size = icp_data.get('company_size_min', 0)
        max_size = icp_data.get('company_size_max', float('inf'))
        
        if min_size <= company_size <= max_size:
            score += 20
            breakdown['company_size_match'] = 20
        elif company_size > 0:  # Partial match
            if company_size < min_size:
                score += 10
                breakdown['company_size_match'] = 10
            elif company_size > max_size:
                score += 15
                breakdown['company_size_match'] = 15
        else:
            breakdown['company_size_match'] = 0
        
        # Job title match (25 points)
        lead_title = lead_data.get('job_title', '').lower()
        target_titles = [title.lower() for title in icp_data.get('job_titles', [])]
        
        if target_titles and any(target in lead_title for target in target_titles):
            score += 25
            breakdown['job_title_match'] = 25
        elif lead_title and any(keyword in lead_title for keyword in ['manager', 'director', 'vp', 'head', 'chief']):
            score += 15
            breakdown['job_title_match'] = 15
        else:
            breakdown['job_title_match'] = 0
        
        # Location match (15 points)
        lead_location = lead_data.get('location', '').lower()
        target_locations = [loc.lower() for loc in icp_data.get('locations', [])]
        
        if target_locations and any(target in lead_location for target in target_locations):
            score += 15
            breakdown['location_match'] = 15
        elif lead_location:
            score += 5  # Partial credit for having location
            breakdown['location_match'] = 5
        else:
            breakdown['location_match'] = 0
        
        # Pain points match (10 points)
        lead_pain_points = [p.lower() for p in lead_data.get('pain_points', [])]
        target_pain_points = [p.lower() for p in icp_data.get('pain_points', [])]
        
        if target_pain_points and any(point in target_pain_points for point in lead_pain_points):
            score += 10
            breakdown['pain_points_match'] = 10
        else:
            breakdown['pain_points_match'] = 0
        
        return min(score, 100)
    
    def _combine_scores(self, simple_score: int, ai_probability: float) -> int:
        """Combine simple score with AI probability."""
        # Weight: 70% simple score, 30% AI probability
        combined = int((simple_score * 0.7) + (ai_probability * 0.3))
        return min(combined, 100)
    
    def _get_priority_level(self, score: int) -> str:
        """Get priority level based on score."""
        if score >= 80:
            return "High Priority"
        elif score >= 60:
            return "Medium Priority"
        elif score >= 40:
            return "Low Priority"
        else:
            return "Disqualify"
    
    def _get_scoring_breakdown(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Get detailed scoring breakdown."""
        return {
            'industry_match': self._check_industry_match(lead_data, icp_data),
            'company_size_match': self._check_company_size_match(lead_data, icp_data),
            'job_title_match': self._check_job_title_match(lead_data, icp_data),
            'location_match': self._check_location_match(lead_data, icp_data),
            'pain_points_match': self._check_pain_points_match(lead_data, icp_data)
        }
    
    def _check_industry_match(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Check industry match details."""
        lead_industry = lead_data.get('industry', '')
        target_industry = icp_data.get('industry', '')
        
        return {
            'lead_industry': lead_industry,
            'target_industry': target_industry,
            'matches': lead_industry.lower() == target_industry.lower(),
            'score': 30 if lead_industry.lower() == target_industry.lower() else 0
        }
    
    def _check_company_size_match(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Check company size match details."""
        company_size = lead_data.get('company_size', 0)
        min_size = icp_data.get('company_size_min', 0)
        max_size = icp_data.get('company_size_max', float('inf'))
        
        return {
            'lead_size': company_size,
            'target_range': f"{min_size}-{max_size if max_size != float('inf') else '∞'}",
            'matches': min_size <= company_size <= max_size,
            'score': 20 if min_size <= company_size <= max_size else 0
        }
    
    def _check_job_title_match(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Check job title match details."""
        lead_title = lead_data.get('job_title', '')
        target_titles = icp_data.get('job_titles', [])
        
        matches = any(target.lower() in lead_title.lower() for target in target_titles) if target_titles else False
        
        return {
            'lead_title': lead_title,
            'target_titles': target_titles,
            'matches': matches,
            'score': 25 if matches else 0
        }
    
    def _check_location_match(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Check location match details."""
        lead_location = lead_data.get('location', '')
        target_locations = icp_data.get('locations', [])
        
        matches = any(target.lower() in lead_location.lower() for target in target_locations) if target_locations else False
        
        return {
            'lead_location': lead_location,
            'target_locations': target_locations,
            'matches': matches,
            'score': 15 if matches else 0
        }
    
    def _check_pain_points_match(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Check pain points match details."""
        lead_pain_points = lead_data.get('pain_points', [])
        target_pain_points = icp_data.get('pain_points', [])
        
        matches = any(point.lower() in [p.lower() for p in target_pain_points] for point in lead_pain_points) if target_pain_points else False
        
        return {
            'lead_pain_points': lead_pain_points,
            'target_pain_points': target_pain_points,
            'matches': matches,
            'score': 10 if matches else 0
        }
    
    def _get_fallback_score(self, lead_data: Dict, icp_data: Dict) -> Dict:
        """Get fallback score when AI service fails."""
        simple_score = self._calculate_simple_score(lead_data, icp_data)
        
        return {
            'score': simple_score,
            'simple_score': simple_score,
            'ai_probability': 0,
            'confidence': 0.3,
            'matching_factors': [],
            'concerns': ["AI analysis unavailable"],
            'recommendations': ["Manual review recommended"],
            'priority_level': self._get_priority_level(simple_score),
            'scoring_breakdown': self._get_scoring_breakdown(lead_data, icp_data),
            'fallback_mode': True
        }
    
    def _get_basic_filtering_prompt(self, icp_data: Dict) -> str:
        """Get basic filtering prompt when AI service fails."""
        industry = icp_data.get('industry', 'your industry')
        company_size_min = icp_data.get('company_size_min', 'any')
        company_size_max = icp_data.get('company_size_max', 'any')
        job_titles = icp_data.get('job_titles', [])
        
        return f"""# Basic Lead Filtering Guidelines

## Primary Criteria
- **Industry**: {industry}
- **Company Size**: {company_size_min} - {company_size_max} employees
- **Job Titles**: {', '.join(job_titles) if job_titles else 'Any relevant role'}

## Scoring
- High Priority (80-100%): Meets all primary criteria
- Medium Priority (60-79%): Meets most primary criteria
- Low Priority (40-59%): Meets some primary criteria
- Disqualify (<40%): Missing critical criteria

## Next Steps
1. Check industry match
2. Verify company size
3. Confirm job title relevance
4. Assess overall fit"""
    
    def _get_default_scoring_weights(self) -> Dict:
        """Get default scoring weights for different criteria."""
        return {
            'industry': 30,
            'company_size': 20,
            'job_title': 25,
            'location': 15,
            'pain_points': 10
        }
    
    def batch_score_leads(self, leads: List[Dict], icp_data: Dict) -> List[Dict]:
        """Score multiple leads in batch."""
        results = []
        
        for lead in leads:
            try:
                score_result = self.score_lead(lead, icp_data)
                score_result['lead_id'] = lead.get('id', 'unknown')
                results.append(score_result)
            except Exception as e:
                logger.error(f"Error scoring lead {lead.get('id', 'unknown')}: {e}")
                results.append({
                    'lead_id': lead.get('id', 'unknown'),
                    'score': 0,
                    'error': str(e),
                    'priority_level': 'Error'
                })
        
        return results


# Global instance
simple_filtering_agent = SimpleLeadFilteringAgent()
