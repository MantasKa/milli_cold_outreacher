"""
Advanced Prompt Engineering Module
Provides sophisticated prompting strategies for AI agents
"""
import json
import logging
from typing import Dict, List, Any, Optional
from enum import Enum

logger = logging.getLogger(__name__)

class PromptStrategy(Enum):
    """Enumeration of prompt strategies"""
    CHAIN_OF_THOUGHT = "chain_of_thought"
    FEW_SHOT = "few_shot"
    ZERO_SHOT = "zero_shot"
    REACT = "react"
    SELF_CONSISTENCY = "self_consistency"

class PromptTemplate:
    """Template for generating prompts"""
    
    def __init__(self, strategy: PromptStrategy, template: str, examples: List[Dict] = None):
        self.strategy = strategy
        self.template = template
        self.examples = examples or []
    
    def generate(self, **kwargs) -> str:
        """Generate prompt from template"""
        return self.template.format(**kwargs)

class PromptEngineer:
    """
    Advanced Prompt Engineering system for generating high-quality prompts
    """
    
    def __init__(self):
        self.templates = self._initialize_templates()
        self.prompt_history = []
    
    def _initialize_templates(self) -> Dict[str, PromptTemplate]:
        """Initialize prompt templates"""
        return {
            "icp_generation": PromptTemplate(
                strategy=PromptStrategy.CHAIN_OF_THOUGHT,
                template="""
You are an expert sales strategist and ideal customer profile (ICP) specialist. Your task is to create a comprehensive ICP for the given company.

Company Information:
- Name: {company_name}
- Industry: {industry}
- Size: {company_size}
- Location: {location}
- Description: {description}
- Website: {website}

Please follow this step-by-step approach:

1. **Analyze the Company Context**
   - What industry trends affect this company?
   - What are the typical challenges in this industry?
   - What growth stage is this company likely in?

2. **Identify Target Demographics**
   - Company size range
   - Industry verticals
   - Geographic focus
   - Technology adoption level

3. **Determine Psychographics**
   - Company culture and values
   - Decision-making style
   - Risk tolerance
   - Innovation appetite

4. **Map Behavioral Patterns**
   - Buying behavior patterns
   - Research and evaluation process
   - Budget planning cycles
   - Vendor selection criteria

5. **Identify Pain Points**
   - Primary business challenges
   - Operational inefficiencies
   - Growth barriers
   - Competitive pressures

6. **Define Success Metrics**
   - What success looks like for them
   - Key performance indicators
   - ROI expectations
   - Timeline for results

7. **Determine Ideal Timing**
   - When are they most likely to buy?
   - Seasonal patterns
   - Budget cycles
   - Trigger events

8. **Estimate Budget Range**
   - Typical spend for solutions
   - Budget approval process
   - Cost sensitivity

9. **Identify Decision Makers**
   - Key roles in purchasing
   - Influence hierarchy
   - Stakeholder priorities

Please provide your analysis in JSON format with the following structure:
{{
    "target_demographics": {{
        "company_size": "string",
        "industry": "string",
        "location": "string",
        "technology_adoption": "string"
    }},
    "psychographics": {{
        "company_culture": "string",
        "values": ["string"],
        "decision_making_style": "string",
        "risk_tolerance": "string",
        "innovation_appetite": "string"
    }},
    "behavioral_patterns": {{
        "buying_behavior": "string",
        "research_process": "string",
        "evaluation_criteria": ["string"],
        "vendor_selection": "string"
    }},
    "pain_points": ["string"],
    "success_metrics": {{
        "primary_goals": ["string"],
        "kpis": ["string"],
        "roi_expectations": "string",
        "timeline": "string"
    }},
    "ideal_timing": {{
        "buying_seasons": ["string"],
        "budget_cycles": "string",
        "trigger_events": ["string"]
    }},
    "budget_range": {{
        "min_budget": "number",
        "max_budget": "number",
        "currency": "string",
        "approval_process": "string"
    }},
    "decision_makers": {{
        "primary_roles": ["string"],
        "influence_hierarchy": ["string"],
        "stakeholder_priorities": ["string"]
    }},
    "confidence_score": "number",
    "reasoning": "string"
}}
""",
                examples=[
                    {
                        "company_name": "TechCorp Inc",
                        "industry": "SaaS",
                        "company_size": "50-200 employees",
                        "location": "San Francisco, CA",
                        "description": "B2B software company providing project management solutions",
                        "website": "https://techcorp.com",
                        "expected_output": "Comprehensive ICP with detailed analysis"
                    }
                ]
            ),
            
            "lead_scoring": PromptTemplate(
                strategy=PromptStrategy.FEW_SHOT,
                template="""
You are an expert lead scoring specialist. Your task is to score leads based on their fit with the given ICP profile.

ICP Profile:
{icp_profile}

Lead Information:
- Company: {company_name}
- Industry: {industry}
- Size: {company_size}
- Location: {location}
- Description: {description}
- Website: {website}
- Additional Data: {additional_data}

Please score this lead on a scale of 0-100 based on:
1. Demographic fit (0-25 points)
2. Psychographic alignment (0-25 points)
3. Behavioral indicators (0-25 points)
4. Pain point relevance (0-25 points)

Provide your analysis in JSON format:
{{
    "overall_score": "number",
    "demographic_score": "number",
    "psychographic_score": "number",
    "behavioral_score": "number",
    "pain_point_score": "number",
    "reasoning": "string",
    "recommendations": ["string"],
    "confidence": "number"
}}
""",
                examples=[
                    {
                        "icp_profile": "B2B SaaS companies, 50-200 employees, tech-savvy, growth-focused",
                        "company_name": "StartupXYZ",
                        "industry": "SaaS",
                        "company_size": "75 employees",
                        "location": "Austin, TX",
                        "description": "Fast-growing SaaS startup",
                        "website": "https://startupxyz.com",
                        "additional_data": "High growth, tech-focused",
                        "expected_output": "High score due to perfect demographic and psychographic fit"
                    }
                ]
            ),
            
            "validation": PromptTemplate(
                strategy=PromptStrategy.REACT,
                template="""
You are a quality assurance specialist. Your task is to validate the following ICP profile for accuracy, completeness, and business value.

ICP Profile to validate:
{icp_profile}

Please follow this validation process:

1. **Completeness Check**
   - Are all required fields present?
   - Is the information detailed enough?
   - Are there any missing critical elements?

2. **Accuracy Assessment**
   - Is the analysis logically sound?
   - Are the conclusions supported by the data?
   - Are there any inconsistencies?

3. **Business Value Evaluation**
   - Will this ICP help identify good leads?
   - Is it specific enough to be actionable?
   - Are the pain points realistic and relevant?

4. **Quality Scoring**
   - Rate overall quality (0-100)
   - Identify specific strengths
   - Highlight areas for improvement

Provide your validation in JSON format:
{{
    "is_valid": "boolean",
    "completeness_score": "number",
    "accuracy_score": "number",
    "business_value_score": "number",
    "overall_quality": "number",
    "strengths": ["string"],
    "weaknesses": ["string"],
    "improvements": ["string"],
    "confidence": "number"
}}
"""
            ),
            
            # Lead Discovery Templates
            "lead_discovery": PromptTemplate(
                strategy=PromptStrategy.CHAIN_OF_THOUGHT,
                template="""
You are an expert lead generation specialist. Your task is to generate comprehensive search strategies to find potential leads based on an ICP profile.

ICP Profile:
{icp_profile}

Your task is to create search strategies for the following categories:

1. Company Search Strategies:
   - Generate web search queries to find companies matching the ICP
   - Include industry-specific terms, company size indicators, and location filters
   - Consider technology stack and pain point targeting

2. Contact Discovery Strategies:
   - Create queries to find decision makers and key contacts
   - Include role-specific searches (CTO, VP Engineering, etc.)
   - Consider LinkedIn and other professional networks

3. Industry-Specific Strategies:
   - Generate industry database searches
   - Include trade association and directory searches
   - Consider industry-specific platforms and forums

4. Pain Point Targeting Strategies:
   - Create searches around specific pain points
   - Include problem-solving and solution-seeking queries
   - Consider discussion forums and Q&A platforms

For each strategy, provide:
- Strategy name and type
- Specific search queries
- Expected results and success criteria
- Platform recommendations
- Search parameters and filters

Format your response as JSON with the following structure:
{{
    "web": [
        {{
            "strategy_name": "<strategy name>",
            "queries": ["<query1>", "<query2>", "<query3>"],
            "platform": "web_search",
            "expected_results": <number>,
            "success_criteria": "<criteria>"
        }}
    ],
    "social": [
        {{
            "strategy_name": "<strategy name>",
            "queries": ["<query1>", "<query2>", "<query3>"],
            "platform": "linkedin",
            "expected_results": <number>,
            "success_criteria": "<criteria>"
        }}
    ],
    "industry": [
        {{
            "strategy_name": "<strategy name>",
            "queries": ["<query1>", "<query2>", "<query3>"],
            "platform": "industry_database",
            "expected_results": <number>,
            "success_criteria": "<criteria>"
        }}
    ]
}}
                """
            ),
            
            "lead_validation": PromptTemplate(
                strategy=PromptStrategy.FEW_SHOT,
                template="""
You are an expert lead validation specialist. Your task is to validate discovered leads against an ICP profile and assign quality scores.

ICP Profile:
{icp_profile}

Lead to Validate:
{lead}

Validation Criteria:
1. Company Size Match (exact match = 1.0, close = 0.8, different = 0.3)
2. Industry Alignment (exact = 1.0, related = 0.7, different = 0.2)
3. Location Match (exact = 1.0, same region = 0.6, different = 0.3)
4. Pain Point Relevance (high = 1.0, medium = 0.6, low = 0.3)
5. Decision Maker Availability (available = 1.0, partial = 0.6, none = 0.2)
6. Technology Stack Match (exact = 1.0, partial = 0.7, different = 0.3)
7. Contact Information Quality (complete = 1.0, partial = 0.6, minimal = 0.3)

Examples of validation scoring:

Example 1:
- ICP: Mid-size SaaS companies, CTOs, scaling challenges
- Lead: TechCorp (200 employees, SaaS, CTO available, scaling issues)
- Score: 0.95 (excellent match)

Example 2:
- ICP: Enterprise healthcare, VPs, compliance needs
- Lead: MedStart (50 employees, healthcare, compliance officer available)
- Score: 0.75 (good match, size difference)

Example 3:
- ICP: Mid-size fintech, CTOs, security concerns
- Lead: RetailCorp (500 employees, retail, no tech contact)
- Score: 0.25 (poor match, wrong industry)

Please validate the lead and provide:
1. Overall validation score (0-1)
2. Individual criteria scores
3. Validation reasoning
4. Quality indicators
5. Recommendations for improvement

Format your response as JSON:
{{
    "validation_score": <number>,
    "criteria_scores": {{
        "company_size": <number>,
        "industry": <number>,
        "location": <number>,
        "pain_points": <number>,
        "decision_makers": <number>,
        "technology": <number>,
        "contact_info": <number>
    }},
    "reasoning": "<detailed explanation>",
    "quality_indicators": {{
        "has_website": <boolean>,
        "has_contacts": <boolean>,
        "has_description": <boolean>,
        "has_location": <boolean>,
        "has_industry": <boolean>
    }},
    "recommendations": ["<recommendation1>", "<recommendation2>"],
    "is_valid": <boolean>
}}
                """
            ),
            
            "search_strategy_generation": PromptTemplate(
                strategy=PromptStrategy.REACT,
                template="""
You are an expert search strategy generator. Your task is to create intelligent search strategies for lead discovery.

ICP Profile:
{icp_profile}

Search Parameters:
{search_parameters}

Think step by step:

1. Analyze the ICP profile to understand:
   - Target industry and company characteristics
   - Decision maker roles and responsibilities
   - Pain points and challenges
   - Technology preferences
   - Geographic preferences

2. Consider different search approaches:
   - Web search engines (Google, DuckDuckGo, Bing)
   - Social media platforms (LinkedIn, Twitter, Facebook)
   - Industry databases and directories
   - Professional networks and forums
   - Company databases and APIs

3. Generate specific search queries for each platform:
   - Use industry-specific terminology
   - Include company size indicators
   - Add location filters
   - Incorporate pain point keywords
   - Include technology stack terms

4. Optimize queries for each platform:
   - Web search: Use search operators and keywords
   - Social media: Include hashtags and platform-specific terms
   - Industry databases: Use industry terminology
   - Professional networks: Focus on role-based searches

5. Set success criteria and expected results for each strategy

Format your response as JSON with comprehensive search strategies:
{{
    "strategies": [
        {{
            "name": "<strategy name>",
            "type": "<web|social|industry|api>",
            "platform": "<specific platform>",
            "queries": ["<query1>", "<query2>", "<query3>"],
            "parameters": {{
                "max_results": <number>,
                "filters": {<filters>},
                "sort_by": "<relevance|date|popularity>"
            }},
            "expected_results": <number>,
            "success_criteria": "<criteria>",
            "optimization_notes": "<notes>"
        }}
    ],
    "overall_approach": "<summary of approach>",
    "expected_total_results": <number>,
    "quality_threshold": <number>
}}
                """
            ),
            
            "lead_ranking": PromptTemplate(
                strategy=PromptStrategy.SELF_CONSISTENCY,
                template="""
You are an expert lead ranking specialist. Your task is to rank discovered leads by their fit with an ICP profile.

ICP Profile:
{icp_profile}

Leads to Rank:
{leads}

Ranking Criteria:
1. ICP Fit Score (0-10): How well does the lead match the ICP profile?
2. Company Size Match (0-10): Does the company size align with target?
3. Industry Alignment (0-10): Is the industry a good match?
4. Pain Point Relevance (0-10): Do they have the identified pain points?
5. Decision Maker Availability (0-10): Are key contacts available?
6. Overall Quality (0-10): Data completeness and accuracy
7. Contact Information (0-10): Quality and completeness of contact details
8. Engagement Potential (0-10): Likelihood of engagement

For each lead, provide:
1. Individual scores for each criteria
2. Overall ranking score
3. Ranking position
4. Reasoning for the ranking
5. Key strengths and weaknesses
6. Recommendations for improvement

Format your response as JSON:
{{
    "ranked_leads": [
        {{
            "company_name": "<name>",
            "ranking_position": <number>,
            "overall_score": <number>,
            "criteria_scores": {{
                "icp_fit": <number>,
                "company_size": <number>,
                "industry": <number>,
                "pain_points": <number>,
                "decision_makers": <number>,
                "quality": <number>,
                "contact_info": <number>,
                "engagement": <number>
            }},
            "reasoning": "<explanation>",
            "strengths": ["<strength1>", "<strength2>"],
            "weaknesses": ["<weakness1>", "<weakness2>"],
            "recommendations": ["<rec1>", "<rec2>"]
        }}
    ],
    "ranking_summary": {{
        "total_leads": <number>,
        "high_quality": <number>,
        "medium_quality": <number>,
        "low_quality": <number>,
        "average_score": <number>
    }}
}}
                """
            )
        }
    
    def generate_prompt(self, template_name: str, **kwargs) -> str:
        """Generate a prompt using the specified template"""
        try:
            if template_name not in self.templates:
                raise ValueError(f"Template '{template_name}' not found")
            
            template = self.templates[template_name]
            prompt = template.generate(**kwargs)
            
            # Log the prompt generation
            self.prompt_history.append({
                "template": template_name,
                "strategy": template.strategy.value,
                "timestamp": self._get_timestamp(),
                "kwargs": kwargs
            })
            
            return prompt
            
        except Exception as e:
            logger.error(f"Error generating prompt: {str(e)}")
            raise
    
    def generate_chain_of_thought_prompt(self, task: str, context: Dict[str, Any]) -> str:
        """Generate a chain of thought prompt"""
        return f"""
You are an expert analyst. Please solve this task step by step:

Task: {task}

Context: {json.dumps(context, indent=2)}

Please think through this problem step by step:
1. What is the problem asking for?
2. What information do I have?
3. What approach should I take?
4. What are the key considerations?
5. What is my final answer?

Provide your reasoning and final answer in a clear, structured format.
"""
    
    def generate_few_shot_prompt(self, task: str, examples: List[Dict], input_data: Dict[str, Any]) -> str:
        """Generate a few-shot learning prompt"""
        examples_text = "\n\n".join([
            f"Example {i+1}:\nInput: {json.dumps(ex['input'], indent=2)}\nOutput: {json.dumps(ex['output'], indent=2)}"
            for i, ex in enumerate(examples)
        ])
        
        return f"""
You are an expert at this task. Here are some examples:

{examples_text}

Now, please solve this new case:

Input: {json.dumps(input_data, indent=2)}

Output:
"""
    
    def generate_react_prompt(self, task: str, context: Dict[str, Any]) -> str:
        """Generate a ReAct (Reasoning + Acting) prompt"""
        return f"""
You are an expert problem solver. Use the ReAct approach: Reason about the problem, then Act to solve it.

Task: {task}
Context: {json.dumps(context, indent=2)}

Please follow this format:
Thought: [Your reasoning about what to do next]
Action: [The action you want to take]
Observation: [What you observe from the action]
... (repeat until you have enough information)
Thought: [Final reasoning]
Action: [Final action]
Final Answer: [Your final answer]

Begin:
"""
    
    def optimize_prompt(self, prompt: str, feedback: Dict[str, Any]) -> str:
        """Optimize a prompt based on feedback"""
        # Simple optimization based on feedback
        if feedback.get("too_long"):
            # Split into smaller parts
            sentences = prompt.split(". ")
            return ". ".join(sentences[:len(sentences)//2]) + "."
        
        if feedback.get("too_short"):
            # Add more detail
            return prompt + "\n\nPlease provide detailed analysis and reasoning."
        
        if feedback.get("unclear"):
            # Add clarification
            return prompt + "\n\nPlease be specific and provide clear examples."
        
        return prompt
    
    def get_prompt_analytics(self) -> Dict[str, Any]:
        """Get analytics about prompt usage"""
        if not self.prompt_history:
            return {"message": "No prompts generated yet"}
        
        strategy_counts = {}
        template_counts = {}
        
        for entry in self.prompt_history:
            strategy = entry["strategy"]
            template = entry["template"]
            
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1
            template_counts[template] = template_counts.get(template, 0) + 1
        
        return {
            "total_prompts": len(self.prompt_history),
            "strategy_distribution": strategy_counts,
            "template_usage": template_counts,
            "most_used_template": max(template_counts, key=template_counts.get) if template_counts else None,
            "most_used_strategy": max(strategy_counts, key=strategy_counts.get) if strategy_counts else None
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def add_custom_template(self, name: str, strategy: PromptStrategy, template: str, examples: List[Dict] = None):
        """Add a custom prompt template"""
        self.templates[name] = PromptTemplate(strategy, template, examples)
        logger.info(f"Added custom template: {name}")
    
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """Get a template by name"""
        return self.templates.get(name)
    
    def list_templates(self) -> List[str]:
        """List all available templates"""
        return list(self.templates.keys())
