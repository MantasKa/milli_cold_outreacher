"""
Advanced ICP Generation Agent
Generates intelligent Ideal Customer Profiles using multiple AI models
"""
import asyncio
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import tiktoken
from anthropic import Anthropic
from openai import OpenAI
import redis
from config import settings

logger = logging.getLogger(__name__)

class AdvancedICPGenerationAgent:
    """
    Advanced ICP Generation Agent that uses multiple AI models
    to generate high-quality Ideal Customer Profiles
    """
    
    def __init__(self):
        self.anthropic_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.encoding = tiktoken.get_encoding("cl100k_base")
        
        # Models that don't support custom temperature parameters
        self.no_temperature_models = {
            "gpt-5", "o3-mini", "o3", "o1-preview", "o1-mini"
        }
    
    def _supports_temperature(self, model: str) -> bool:
        """Check if the model supports custom temperature parameters"""
        return model.lower() not in self.no_temperature_models
        
    async def generate_icp(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate an ICP profile for a company using multiple AI models
        
        Args:
            company_info: Dictionary containing company information
            
        Returns:
            Dictionary containing the generated ICP profile
        """
        try:
            # Check cache first
            cache_key = f"icp:{hash(str(company_info))}"
            cached_result = self.redis_client.get(cache_key)
            if cached_result:
                logger.info("Returning cached ICP result")
                return json.loads(cached_result)
            
            # Generate ICP using multiple models
            primary_result = await self._generate_with_primary_model(company_info)
            validation_result = await self._validate_with_secondary_model(primary_result)
            
            # Combine results
            final_icp = self._combine_results(primary_result, validation_result)
            
            # Cache result
            self.redis_client.setex(cache_key, settings.CACHE_TTL, json.dumps(final_icp))
            
            logger.info(f"Successfully generated ICP for company: {company_info.get('name', 'Unknown')}")
            return final_icp
            
        except Exception as e:
            logger.error(f"Error generating ICP: {str(e)}")
            raise
    
    async def _generate_with_primary_model(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate ICP using the primary model"""
        try:
            prompt = self._build_icp_prompt(company_info)
            model = settings.DEFAULT_MODEL
            
            # Prepare API call parameters
            api_params = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_completion_tokens": settings.MAX_TOKENS
            }
            
            # Only add temperature if the model supports it
            if self._supports_temperature(model):
                api_params["temperature"] = settings.TEMPERATURE
                logger.info(f"Using temperature {settings.TEMPERATURE} for model {model}")
            else:
                logger.info(f"Model {model} does not support custom temperature, using default")
            
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                **api_params
            )
            
            result = response.choices[0].message.content
            return self._parse_icp_result(result, model)
            
        except Exception as e:
            logger.error(f"Error with primary model: {str(e)}")
            raise
    
    async def _validate_with_secondary_model(self, icp_result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate ICP using secondary model (Claude)"""
        try:
            validation_prompt = self._build_validation_prompt(icp_result)
            model = settings.FALLBACK_MODEL
            
            # Prepare API call parameters
            api_params = {
                "model": model,
                "max_tokens": settings.MAX_TOKENS,
                "messages": [{"role": "user", "content": validation_prompt}]
            }
            
            # Only add temperature if the model supports it
            if self._supports_temperature(model):
                api_params["temperature"] = settings.TEMPERATURE
                logger.info(f"Using temperature {settings.TEMPERATURE} for validation model {model}")
            else:
                logger.info(f"Validation model {model} does not support custom temperature, using default")
            
            response = await asyncio.to_thread(
                self.anthropic_client.messages.create,
                **api_params
            )
            
            result = response.content[0].text
            return self._parse_validation_result(result)
            
        except Exception as e:
            logger.error(f"Error with secondary model: {str(e)}")
            return {"confidence": 0.5, "feedback": "Validation failed"}
    
    def _build_icp_prompt(self, company_info: Dict[str, Any]) -> str:
        """Build the ICP generation prompt"""
        return f"""
        Generate a comprehensive Ideal Customer Profile (ICP) for the following company:
        
        Company Information:
        - Name: {company_info.get('name', 'N/A')}
        - Industry: {company_info.get('industry', 'N/A')}
        - Size: {company_info.get('size', 'N/A')}
        - Location: {company_info.get('location', 'N/A')}
        - Description: {company_info.get('description', 'N/A')}
        - Website: {company_info.get('website', 'N/A')}
        
        Please generate an ICP that includes:
        1. Target Demographics (company size, industry, location)
        2. Psychographics (company culture, values, pain points)
        3. Behavioral Patterns (buying behavior, decision-making process)
        4. Pain Points (specific challenges they face)
        5. Success Metrics (what success looks like for them)
        6. Ideal Timing (when they're most likely to buy)
        7. Budget Range (estimated budget for relevant solutions)
        8. Decision Makers (key roles involved in purchasing)
        
        Format the response as a JSON object with these fields.
        """
    
    def _build_validation_prompt(self, icp_result: Dict[str, Any]) -> str:
        """Build the validation prompt"""
        return f"""
        Please validate the following ICP profile and provide:
        1. Confidence score (0-1) for the overall quality
        2. Specific feedback on each section
        3. Suggestions for improvement
        4. Any potential issues or inconsistencies
        
        ICP Profile to validate:
        {json.dumps(icp_result, indent=2)}
        
        Respond in JSON format with fields: confidence, feedback, suggestions, issues
        """
    
    def _parse_icp_result(self, result: str, model: str) -> Dict[str, Any]:
        """Parse the ICP generation result"""
        try:
            # Try to extract JSON from the result
            if "```json" in result:
                json_start = result.find("```json") + 7
                json_end = result.find("```", json_start)
                json_str = result[json_start:json_end].strip()
            else:
                json_str = result.strip()
            
            icp_data = json.loads(json_str)
            
            # Add metadata
            icp_data["metadata"] = {
                "generated_at": datetime.now().isoformat(),
                "model_used": model,
                "ai_generated": True,
                "confidence_score": 0.8  # Default confidence
            }
            
            return icp_data
            
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON, returning structured text")
            return {
                "raw_result": result,
                "metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "model_used": model,
                    "ai_generated": True,
                    "confidence_score": 0.5
                }
            }
    
    def _parse_validation_result(self, result: str) -> Dict[str, Any]:
        """Parse the validation result"""
        try:
            if "```json" in result:
                json_start = result.find("```json") + 7
                json_end = result.find("```", json_start)
                json_str = result[json_start:json_end].strip()
            else:
                json_str = result.strip()
            
            return json.loads(json_str)
            
        except json.JSONDecodeError:
            return {
                "confidence": 0.5,
                "feedback": "Validation parsing failed",
                "suggestions": [],
                "issues": []
            }
    
    def _combine_results(self, primary_result: Dict[str, Any], validation_result: Dict[str, Any]) -> Dict[str, Any]:
        """Combine primary and validation results"""
        combined = primary_result.copy()
        
        # Update confidence score based on validation
        if "confidence" in validation_result:
            combined["metadata"]["confidence_score"] = validation_result["confidence"]
        
        # Add validation feedback
        combined["validation"] = validation_result
        
        return combined
    
    def get_token_count(self, text: str) -> int:
        """Get token count for text"""
        return len(self.encoding.encode(text))
    
    async def batch_generate_icps(self, companies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate ICPs for multiple companies in batch"""
        tasks = [self.generate_icp(company) for company in companies]
        return await asyncio.gather(*tasks, return_exceptions=True)
