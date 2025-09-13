"""Simple ICP Generation Agent for AI-powered ICP building assistance."""

from typing import Dict, List, Optional
from loguru import logger

from src.core.ai_icp_service import ai_icp_service


class SimpleICPGenerationAgent:
    """Simplified ICP generation agent focused on core functionality."""
    
    def __init__(self):
        self.ai_service = ai_icp_service
        self.industry_knowledge = self._load_industry_knowledge()
    
    def generate_comprehensive_icp(self, user_input: Dict) -> Dict:
        """Generate ICP with AI assistance - simplified version."""
        try:
            # Use existing AI service methods
            suggestions = self.ai_service.generate_icp_suggestions(
                industry=user_input.get('industry', ''),
                company_size=user_input.get('company_size'),
                current_criteria=user_input
            )
            
            # Process and structure the suggestions
            structured_icp = self._structure_icp_from_suggestions(suggestions, user_input)
            
            # Add industry-specific insights
            industry_insights = self._get_industry_insights(user_input.get('industry', ''))
            structured_icp.update(industry_insights)
            
            # Add confidence score
            structured_icp['ai_confidence_score'] = self._calculate_confidence_score(suggestions)
            
            logger.info(f"Generated comprehensive ICP for industry: {user_input.get('industry', 'Unknown')}")
            return structured_icp
            
        except Exception as e:
            logger.error(f"Error generating comprehensive ICP: {e}")
            return self._get_fallback_icp(user_input)
    
    def _structure_icp_from_suggestions(self, suggestions: List, user_input: Dict) -> Dict:
        """Convert AI suggestions into structured ICP data."""
        structured_icp = {
            'pain_points': [],
            'job_titles': [],
            'technology_stack': [],
            'budget_considerations': [],
            'geographic_targeting': [],
            'ai_suggestions': []
        }
        
        # Process suggestions by category
        for suggestion in suggestions:
            category = suggestion.category.lower().replace(' ', '_')
            
            # Map categories to structured fields
            if category in ['pain_points', 'painpoint']:
                structured_icp['pain_points'].append(suggestion.suggestion)
            elif category in ['job_titles', 'jobtitle', 'decision_makers']:
                structured_icp['job_titles'].append(suggestion.suggestion)
            elif category in ['technology', 'technology_stack', 'tech_stack']:
                structured_icp['technology_stack'].append(suggestion.suggestion)
            elif category in ['budget', 'budget_considerations', 'pricing']:
                structured_icp['budget_considerations'].append(suggestion.suggestion)
            elif category in ['geographic', 'location', 'geographic_targeting']:
                structured_icp['geographic_targeting'].append(suggestion.suggestion)
            
            # Store all suggestions for reference
            structured_icp['ai_suggestions'].append({
                'category': suggestion.category,
                'suggestion': suggestion.suggestion,
                'confidence': suggestion.confidence,
                'reasoning': suggestion.reasoning
            })
        
        return structured_icp
    
    def _get_industry_insights(self, industry: str) -> Dict:
        """Get industry-specific insights from knowledge base."""
        if industry in self.industry_knowledge:
            return self.industry_knowledge[industry]
        return {}
    
    def _calculate_confidence_score(self, suggestions: List) -> float:
        """Calculate overall confidence score based on suggestions."""
        if not suggestions:
            return 0.0
        
        # Calculate weighted average confidence
        total_confidence = sum(s.confidence for s in suggestions)
        return min(total_confidence / len(suggestions), 1.0)
    
    def _get_fallback_icp(self, user_input: Dict) -> Dict:
        """Get fallback ICP when AI service fails."""
        industry = user_input.get('industry', 'General')
        
        return {
            'pain_points': [f"Common challenges in {industry} industry"],
            'job_titles': [f"Decision makers in {industry}"],
            'technology_stack': [f"Common technologies in {industry}"],
            'budget_considerations': ["Budget varies by company size"],
            'geographic_targeting': ["Target your primary markets"],
            'ai_suggestions': [],
            'ai_confidence_score': 0.3,
            'fallback_mode': True
        }
    
    def _load_industry_knowledge(self) -> Dict:
        """Load industry-specific knowledge base."""
        return {
            "Technology": {
                "common_pain_points": [
                    "Scalability challenges", "Technical debt", "Security concerns",
                    "Integration complexity", "Talent acquisition", "Innovation pressure"
                ],
                "typical_roles": [
                    "CTO", "VP of Engineering", "Head of Product", "Technical Director",
                    "Engineering Manager", "Product Manager", "DevOps Lead"
                ],
                "technologies": ["AWS", "Google Cloud", "Microsoft Azure", "Docker", "Kubernetes"],
                "budget_ranges": ["5k-25k", "25k-50k", "50k+"]
            },
            "Healthcare": {
                "common_pain_points": [
                    "Compliance requirements", "Patient data security", "Interoperability",
                    "Cost reduction", "Workflow efficiency", "Regulatory changes"
                ],
                "typical_roles": [
                    "Chief Medical Officer", "IT Director", "Compliance Officer",
                    "Operations Manager", "Clinical Director", "Health IT Manager"
                ],
                "technologies": ["Epic", "Cerner", "Allscripts", "Microsoft", "Oracle"],
                "budget_ranges": ["10k-25k", "25k-50k", "50k+"]
            },
            "Finance": {
                "common_pain_points": [
                    "Regulatory compliance", "Risk management", "Fraud detection",
                    "Customer experience", "Digital transformation", "Data security"
                ],
                "typical_roles": [
                    "CFO", "Risk Manager", "Compliance Director", "Operations Manager",
                    "IT Director", "Chief Risk Officer", "Financial Controller"
                ],
                "technologies": ["Salesforce", "Microsoft Dynamics", "SAP", "Oracle", "IBM"],
                "budget_ranges": ["10k-25k", "25k-50k", "50k+"]
            }
        }
    
    def get_ai_suggestions_summary(self, icp_data: Dict) -> str:
        """Get a summary of AI suggestions for display."""
        suggestions = icp_data.get('ai_suggestions', [])
        
        if not suggestions:
            return "No AI suggestions available."
        
        summary_parts = []
        for suggestion in suggestions[:5]:  # Show top 5 suggestions
            summary_parts.append(f"• {suggestion['category']}: {suggestion['suggestion']}")
        
        return "\n".join(summary_parts)
    
    def validate_icp_data(self, icp_data: Dict) -> Dict:
        """Validate ICP data and return validation results."""
        validation_results = {
            'is_valid': True,
            'warnings': [],
            'recommendations': []
        }
        
        # Check required fields
        required_fields = ['industry']
        for field in required_fields:
            if not icp_data.get(field):
                validation_results['warnings'].append(f"Missing required field: {field}")
                validation_results['is_valid'] = False
        
        # Check if AI suggestions were used
        if not icp_data.get('ai_suggestions'):
            validation_results['recommendations'].append("Consider using AI suggestions to enhance your ICP")
        
        # Check confidence score
        confidence = icp_data.get('ai_confidence_score', 0)
        if confidence < 0.5:
            validation_results['recommendations'].append("Low confidence score - consider refining your criteria")
        
        return validation_results


# Global instance
simple_icp_agent = SimpleICPGenerationAgent()
