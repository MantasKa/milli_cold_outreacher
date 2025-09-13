"""AI-powered ICP (Ideal Customer Profile) service for intelligent suggestions and analysis."""

import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from loguru import logger

from openai import OpenAI
from src.config.settings import get_settings


@dataclass
class AISuggestion:
    """Represents an AI-generated suggestion for ICP building."""
    category: str
    suggestion: str
    confidence: float
    reasoning: str


@dataclass
class ICPAnalysis:
    """Represents AI analysis of an ICP profile."""
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    market_insights: List[str]
    competitive_advantages: List[str]


class AIICPService:
    """AI-powered service for intelligent ICP building and analysis."""
    
    def __init__(self):
        self.settings = get_settings()
        self.is_configured = self._check_ai_configuration()
        
        if self.is_configured:
            self.client = OpenAI(api_key=self.settings.openai_api_key)
            self.model = self.settings.openai_model
        else:
            self.client = None
            self.model = None
        
        # Industry-specific knowledge base
        self.industry_insights = {
            "Technology": {
                "common_pain_points": [
                    "Scalability challenges", "Technical debt", "Security concerns",
                    "Integration complexity", "Talent acquisition", "Innovation pressure"
                ],
                "typical_roles": [
                    "CTO", "VP of Engineering", "Head of Product", "Technical Director",
                    "Engineering Manager", "Product Manager", "DevOps Lead"
                ],
                "budget_ranges": ["5k-25k", "25k-50k", "50k+"],
                "technologies": ["AWS", "Google Cloud", "Microsoft Azure", "Docker", "Kubernetes"]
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
                "budget_ranges": ["10k-25k", "25k-50k", "50k+"],
                "technologies": ["Epic", "Cerner", "Allscripts", "Microsoft", "Oracle"]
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
                "budget_ranges": ["10k-25k", "25k-50k", "50k+"],
                "technologies": ["Salesforce", "Microsoft Dynamics", "SAP", "Oracle", "IBM"]
            }
        }
    
    def _check_ai_configuration(self) -> bool:
        """Check if AI is properly configured."""
        api_key = self.settings.openai_api_key
        return api_key and api_key != "your_openai_api_key_here" and len(api_key) > 10
    
    def _show_configuration_warning(self) -> str:
        """Return configuration warning message."""
        return """
        ⚠️ **AI Features Not Configured**
        
        To use AI-powered features, please:
        1. Get an OpenAI API key from https://platform.openai.com/api-keys
        2. Add it to your `.env` file: `OPENAI_API_KEY=your_api_key_here`
        3. Restart the application
        
        **Current Status:**
        - OpenAI API Key: Not configured
        - AI Features: Limited functionality
        """
    
    def generate_icp_suggestions(self, 
                                industry: str, 
                                company_size: str = None,
                                current_criteria: Dict = None) -> List[AISuggestion]:
        """Generate AI-powered suggestions for ICP building."""
        if not self.is_configured:
            logger.warning("AI not configured, returning industry-specific suggestions only")
            suggestions = self._get_industry_suggestions(industry)
            return suggestions if suggestions else []
        
        try:
            # Build context for AI
            context = self._build_icp_context(industry, company_size, current_criteria)
            
            prompt = f"""
            You are an expert sales and marketing strategist helping to build an Ideal Customer Profile (ICP).
            
            Context:
            {context}
            
            Please provide 5-7 intelligent suggestions for improving this ICP profile. Focus on:
            1. Industry-specific pain points and challenges
            2. Relevant job titles and decision makers
            3. Technology stack recommendations
            4. Budget considerations
            5. Geographic targeting
            6. Company size optimization
            7. Competitive positioning
            
            For each suggestion, provide:
            - Category (e.g., "Pain Points", "Job Titles", "Technology", etc.)
            - Specific suggestion
            - Confidence level (0.0-1.0)
            - Brief reasoning
            
            Format as JSON array with fields: category, suggestion, confidence, reasoning
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert sales strategist and ICP specialist."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            # Parse AI response
            suggestions = self._parse_ai_suggestions(response.choices[0].message.content)
            
            # Add industry-specific insights
            industry_suggestions = self._get_industry_suggestions(industry)
            suggestions.extend(industry_suggestions)
            
            # Sort by confidence
            suggestions.sort(key=lambda x: x.confidence, reverse=True)
            
            return suggestions[:8]  # Return top 8 suggestions
            
        except Exception as e:
            logger.error(f"Error generating ICP suggestions: {e}")
            return []
    
    def analyze_icp_profile(self, icp_data: Dict) -> ICPAnalysis:
        """Analyze an existing ICP profile and provide insights."""
        if not self.is_configured:
            logger.warning("AI not configured, returning basic analysis")
            return ICPAnalysis([], [], [], [], [])
        
        try:
            prompt = f"""
            Analyze this Ideal Customer Profile and provide strategic insights:
            
            ICP Profile:
            {json.dumps(icp_data, indent=2)}
            
            Please provide analysis in these areas:
            1. Strengths - What makes this ICP well-defined?
            2. Weaknesses - What's missing or could be improved?
            3. Recommendations - Specific actionable improvements
            4. Market Insights - Industry trends and opportunities
            5. Competitive Advantages - How this ICP can win in the market
            
            Format as JSON with fields: strengths, weaknesses, recommendations, market_insights, competitive_advantages
            Each field should be an array of strings.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a senior sales strategist and market analyst."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=1200
            )
            
            analysis_data = json.loads(response.choices[0].message.content)
            
            return ICPAnalysis(
                strengths=analysis_data.get("strengths", []),
                weaknesses=analysis_data.get("weaknesses", []),
                recommendations=analysis_data.get("recommendations", []),
                market_insights=analysis_data.get("market_insights", []),
                competitive_advantages=analysis_data.get("competitive_advantages", [])
            )
            
        except Exception as e:
            logger.error(f"Error analyzing ICP profile: {e}")
            return ICPAnalysis([], [], [], [], [])
    
    def suggest_lead_qualification_questions(self, icp_data: Dict) -> List[str]:
        """Generate intelligent lead qualification questions based on ICP."""
        if not self.is_configured:
            logger.warning("AI not configured, returning basic questions")
            return self._get_basic_qualification_questions(icp_data)
        
        try:
            prompt = f"""
            Based on this ICP profile, generate 10-15 intelligent lead qualification questions:
            
            ICP Profile:
            {json.dumps(icp_data, indent=2)}
            
            Focus on:
            - Pain point discovery
            - Budget qualification
            - Decision-making process
            - Timeline assessment
            - Authority verification
            - Technology stack alignment
            - Competitive landscape
            
            Return as a JSON array of question strings.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert sales consultant specializing in lead qualification."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=800
            )
            
            questions = json.loads(response.choices[0].message.content)
            return questions if isinstance(questions, list) else []
            
        except Exception as e:
            logger.error(f"Error generating qualification questions: {e}")
            return []
    
    def predict_lead_success_probability(self, lead_data: Dict, icp_data: Dict) -> Dict[str, Any]:
        """Predict the probability of success for a lead based on ICP match."""
        if not self.is_configured:
            logger.warning("AI not configured, returning basic prediction")
            return {"probability": 50, "matching_factors": [], "concerns": [], "next_steps": [], "confidence": 0}
        
        try:
            prompt = f"""
            Analyze this lead against the ICP profile and predict success probability:
            
            Lead Data:
            {json.dumps(lead_data, indent=2)}
            
            ICP Profile:
            {json.dumps(icp_data, indent=2)}
            
            Provide:
            1. Overall success probability (0-100%)
            2. Key matching factors
            3. Potential concerns or red flags
            4. Recommended next steps
            5. Confidence level in prediction
            
            Format as JSON with fields: probability, matching_factors, concerns, next_steps, confidence
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert sales analyst specializing in lead scoring and qualification."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=600
            )
            
            prediction = json.loads(response.choices[0].message.content)
            return prediction
            
        except Exception as e:
            logger.error(f"Error predicting lead success: {e}")
            return {"probability": 0, "matching_factors": [], "concerns": [], "next_steps": [], "confidence": 0}
    
    def generate_personalized_outreach_message(self, 
                                            lead_data: Dict, 
                                            icp_data: Dict,
                                            message_type: str = "email") -> str:
        """Generate personalized outreach message based on ICP and lead data."""
        if not self.is_configured:
            logger.warning("AI not configured, returning basic message")
            return self._get_basic_outreach_message(lead_data, icp_data)
        
        try:
            prompt = f"""
            Create a personalized {message_type} outreach message for this lead based on the ICP profile:
            
            Lead Information:
            {json.dumps(lead_data, indent=2)}
            
            ICP Profile:
            {json.dumps(icp_data, indent=2)}
            
            Requirements:
            - Professional and personalized tone
            - Reference specific pain points from ICP
            - Include relevant value proposition
            - Keep it concise (under 150 words for email)
            - Include a clear call-to-action
            - Make it feel human, not templated
            
            Return only the message content, no additional formatting.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert copywriter specializing in B2B sales outreach."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=300
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating outreach message: {e}")
            return "I'd like to discuss how we can help your business. Please let me know if you're interested in learning more."
    
    def generate_lead_filtering_prompt(self, icp_data: Dict) -> str:
        """Generate AI-powered filtering prompt for lead qualification based on ICP profile."""
        if not self.is_configured:
            logger.warning("AI not configured, returning basic filtering prompt")
            return self._get_basic_filtering_prompt(icp_data)
        
        try:
            prompt = f"""
            Create a comprehensive lead filtering prompt for qualifying leads based on this ICP profile:
            
            ICP Profile:
            {json.dumps(icp_data, indent=2)}
            
            The filtering prompt should be used to evaluate whether a lead matches the ideal customer profile. 
            It should include:
            
            1. **Primary Qualification Criteria** - Must-have attributes that indicate a strong ICP match
            2. **Secondary Qualification Criteria** - Nice-to-have attributes that boost lead quality
            3. **Disqualification Criteria** - Red flags that indicate the lead is not a good fit
            4. **Scoring Guidelines** - How to weight different criteria for lead scoring
            5. **Industry-Specific Considerations** - Special factors relevant to the target industry
            6. **Decision-Making Process** - How to handle edge cases and borderline leads
            
            Format the prompt as a clear, actionable guide that can be used by:
            - Sales teams for manual lead qualification
            - Automated systems for lead scoring
            - AI tools for lead analysis and filtering
            
            Make it specific, measurable, and practical. Include examples where helpful.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert sales operations specialist and lead qualification expert with deep knowledge of B2B sales processes and ideal customer profiling."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=1500
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating lead filtering prompt: {e}")
            return self._get_basic_filtering_prompt(icp_data)
    
    def _build_icp_context(self, industry: str, company_size: str = None, current_criteria: Dict = None) -> str:
        """Build context string for AI prompts."""
        context_parts = [f"Industry: {industry}"]
        
        if company_size:
            context_parts.append(f"Company Size: {company_size}")
        
        if current_criteria:
            for key, value in current_criteria.items():
                if value:
                    context_parts.append(f"{key.replace('_', ' ').title()}: {value}")
        
        return "\n".join(context_parts)
    
    def _parse_ai_suggestions(self, ai_response: str) -> List[AISuggestion]:
        """Parse AI response into AISuggestion objects."""
        try:
            suggestions_data = json.loads(ai_response)
            suggestions = []
            
            for item in suggestions_data:
                suggestion = AISuggestion(
                    category=item.get("category", "General"),
                    suggestion=item.get("suggestion", ""),
                    confidence=float(item.get("confidence", 0.5)),
                    reasoning=item.get("reasoning", "")
                )
                suggestions.append(suggestion)
            
            return suggestions
            
        except Exception as e:
            logger.error(f"Error parsing AI suggestions: {e}")
            return []
    
    def _get_industry_suggestions(self, industry: str) -> List[AISuggestion]:
        """Get industry-specific suggestions from knowledge base."""
        suggestions = []
        
        if industry in self.industry_insights:
            insights = self.industry_insights[industry]
            
            # Pain points suggestions
            for pain_point in insights["common_pain_points"][:3]:
                suggestions.append(AISuggestion(
                    category="Pain Points",
                    suggestion=f"Consider adding '{pain_point}' as a key pain point",
                    confidence=0.8,
                    reasoning=f"Common challenge in {industry} industry"
                ))
            
            # Job titles suggestions
            for role in insights["typical_roles"][:3]:
                suggestions.append(AISuggestion(
                    category="Job Titles",
                    suggestion=f"Add '{role}' to your target job titles",
                    confidence=0.9,
                    reasoning=f"Key decision maker role in {industry}"
                ))
            
            # Technology suggestions
            for tech in insights["technologies"][:2]:
                suggestions.append(AISuggestion(
                    category="Technology",
                    suggestion=f"Consider '{tech}' in your technology stack",
                    confidence=0.7,
                    reasoning=f"Widely used in {industry} sector"
                ))
        else:
            # Fallback suggestions for unknown industries
            suggestions.append(AISuggestion(
                category="General",
                suggestion=f"Research common challenges in the {industry} industry",
                confidence=0.6,
                reasoning=f"Industry-specific insights not available for {industry}"
            ))
        
        return suggestions
    
    def _get_basic_qualification_questions(self, icp_data: Dict) -> List[str]:
        """Get basic qualification questions when AI is not configured."""
        industry = icp_data.get("industry", "your industry")
        return [
            f"What are the main challenges you're facing in {industry}?",
            "What's your current budget for solutions like ours?",
            "Who else is involved in the decision-making process?",
            "What's your timeline for implementing a solution?",
            "What tools or systems are you currently using?",
            "What would success look like for your team?",
            "Have you tried similar solutions before?",
            "What's preventing you from achieving your goals?"
        ]
    
    def _get_basic_outreach_message(self, lead_data: Dict, icp_data: Dict) -> str:
        """Get basic outreach message when AI is not configured."""
        name = lead_data.get("name", "there")
        company = lead_data.get("company", "your company")
        industry = icp_data.get("industry", "your industry")
        
        return f"""Hi {name},

I hope this message finds you well. I noticed that {company} is in the {industry} space, and I believe we might be able to help you with some common challenges in your industry.

I'd love to learn more about your current situation and see if there's a way we can support your goals.

Would you be open to a brief conversation this week?

Best regards,
[Your Name]"""
    
    def _get_basic_filtering_prompt(self, icp_data: Dict) -> str:
        """Get basic filtering prompt when AI is not configured."""
        industry = icp_data.get("industry", "your industry")
        company_size_min = icp_data.get("company_size_min")
        company_size_max = icp_data.get("company_size_max")
        job_titles = icp_data.get("job_titles", [])
        pain_points = icp_data.get("pain_points", [])
        locations = icp_data.get("locations", [])
        
        prompt = f"""# Lead Filtering Prompt for {icp_data.get('name', 'ICP Profile')}

## Primary Qualification Criteria (Must-Have)
- **Industry Match**: Lead must be in {industry} industry
- **Company Size**: Between {company_size_min or 'any'} and {company_size_max or 'any'} employees
- **Decision Maker Role**: Lead must have one of these job titles: {', '.join(job_titles) if job_titles else 'Any relevant decision-making role'}
- **Location**: Lead must be located in: {', '.join(locations) if locations else 'Any target location'}

## Secondary Qualification Criteria (Nice-to-Have)
- **Pain Points**: Lead experiences these challenges: {', '.join(pain_points) if pain_points else 'Industry-specific pain points'}
- **Budget**: Has budget for solutions in your price range
- **Timeline**: Looking to implement solutions within 3-6 months
- **Authority**: Has decision-making authority or strong influence

## Disqualification Criteria (Red Flags)
- Wrong industry or completely unrelated business
- Company size outside target range
- No decision-making authority
- Recently purchased similar solution
- No budget or very low budget
- Wrong geographic location

## Scoring Guidelines
- **High Priority (80-100%)**: Meets all primary criteria + 2+ secondary criteria
- **Medium Priority (60-79%)**: Meets all primary criteria + 1 secondary criteria
- **Low Priority (40-59%)**: Meets most primary criteria but missing key elements
- **Disqualify (<40%)**: Missing critical primary criteria

## Industry-Specific Considerations
- Research common challenges in {industry}
- Consider seasonal factors affecting {industry}
- Look for regulatory compliance needs in {industry}
- Identify technology adoption patterns in {industry}

## Decision-Making Process
1. Check primary criteria first - if any are missing, disqualify
2. Evaluate secondary criteria to determine priority level
3. Look for red flags that would disqualify the lead
4. Consider the overall fit and potential value
5. Document reasoning for future reference"""
        
        return prompt


# Global service instance
ai_icp_service = AIICPService()
