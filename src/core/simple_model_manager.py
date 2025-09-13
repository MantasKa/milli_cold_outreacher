"""Simple Model Manager for basic AI model selection and validation."""

from typing import Dict, List, Optional, Any
from loguru import logger

from src.core.ai_icp_service import ai_icp_service


class SimpleModelManager:
    """Simplified model manager - OpenAI only initially."""
    
    def __init__(self):
        self.primary_model = "gpt-3.5-turbo"  # Start with cheaper model
        self.fallback_model = "gpt-4"  # Use for complex tasks
        self.ai_service = ai_icp_service
        self.model_configs = self._get_model_configs()
    
    def select_model(self, task_type: str, complexity: str = "medium") -> str:
        """Simple model selection logic."""
        try:
            # Check if AI service is configured
            if not self.ai_service.is_configured:
                logger.warning("AI service not configured, using fallback")
                return self.primary_model
            
            # Select model based on task type and complexity
            if task_type == "icp_generation" and complexity == "high":
                return self.fallback_model
            elif task_type == "lead_analysis" and complexity == "high":
                return self.fallback_model
            elif task_type == "filtering_prompt" and complexity == "high":
                return self.fallback_model
            else:
                return self.primary_model
                
        except Exception as e:
            logger.error(f"Error selecting model: {e}")
            return self.primary_model
    
    def validate_response(self, response: str, task_type: str) -> bool:
        """Basic response validation."""
        try:
            if not response or len(response) < 10:
                return False
            
            # Check for common error patterns
            error_patterns = [
                "I'm sorry, I cannot",
                "I don't have access to",
                "I'm not able to",
                "Error:",
                "Exception:",
                "Failed to"
            ]
            
            response_lower = response.lower()
            for pattern in error_patterns:
                if pattern.lower() in response_lower:
                    return False
            
            # Task-specific validation
            if task_type == "icp_generation":
                return self._validate_icp_response(response)
            elif task_type == "lead_analysis":
                return self._validate_lead_analysis_response(response)
            elif task_type == "filtering_prompt":
                return self._validate_filtering_prompt_response(response)
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating response: {e}")
            return False
    
    def _validate_icp_response(self, response: str) -> bool:
        """Validate ICP generation response."""
        # Check for key ICP elements
        icp_keywords = [
            "pain points", "job titles", "industry", "company size",
            "technology", "budget", "location", "decision makers"
        ]
        
        response_lower = response.lower()
        keyword_count = sum(1 for keyword in icp_keywords if keyword in response_lower)
        
        return keyword_count >= 2  # At least 2 ICP keywords should be present
    
    def _validate_lead_analysis_response(self, response: str) -> bool:
        """Validate lead analysis response."""
        # Check for analysis elements
        analysis_keywords = [
            "probability", "score", "matching", "concerns", "recommendations",
            "factors", "priority", "next steps"
        ]
        
        response_lower = response.lower()
        keyword_count = sum(1 for keyword in analysis_keywords if keyword in response_lower)
        
        return keyword_count >= 2  # At least 2 analysis keywords should be present
    
    def _validate_filtering_prompt_response(self, response: str) -> bool:
        """Validate filtering prompt response."""
        # Check for filtering elements
        filtering_keywords = [
            "criteria", "qualification", "scoring", "priority", "disqualify",
            "match", "requirements", "guidelines"
        ]
        
        response_lower = response.lower()
        keyword_count = sum(1 for keyword in filtering_keywords if keyword in response_lower)
        
        return keyword_count >= 2  # At least 2 filtering keywords should be present
    
    def get_model_config(self, model_name: str) -> Dict:
        """Get configuration for a specific model."""
        return self.model_configs.get(model_name, self.model_configs[self.primary_model])
    
    def _get_model_configs(self) -> Dict:
        """Get model configurations."""
        return {
            "gpt-3.5-turbo": {
                "name": "gpt-3.5-turbo",
                "max_tokens": 1000,
                "temperature": 0.7,
                "cost_per_1k_tokens": 0.002,
                "suitable_for": ["icp_generation", "lead_analysis", "filtering_prompt"],
                "description": "Fast and cost-effective for most tasks"
            },
            "gpt-4": {
                "name": "gpt-4",
                "max_tokens": 2000,
                "temperature": 0.6,
                "cost_per_1k_tokens": 0.03,
                "suitable_for": ["complex_icp_generation", "complex_lead_analysis"],
                "description": "High-quality responses for complex tasks"
            }
        }
    
    def estimate_cost(self, task_type: str, complexity: str = "medium") -> float:
        """Estimate cost for a task."""
        model = self.select_model(task_type, complexity)
        config = self.get_model_config(model)
        
        # Rough estimation based on task type
        estimated_tokens = {
            "icp_generation": 500 if complexity == "low" else 800,
            "lead_analysis": 300 if complexity == "low" else 500,
            "filtering_prompt": 400 if complexity == "low" else 600
        }
        
        tokens = estimated_tokens.get(task_type, 500)
        cost_per_1k = config["cost_per_1k_tokens"]
        
        return (tokens / 1000) * cost_per_1k
    
    def get_model_recommendation(self, task_type: str, budget_limit: float = 0.10) -> str:
        """Get model recommendation based on task and budget."""
        try:
            # Estimate costs for both models
            primary_cost = self.estimate_cost(task_type, "medium")
            fallback_cost = self.estimate_cost(task_type, "high")
            
            # If budget allows, use fallback for complex tasks
            if budget_limit >= fallback_cost and task_type in ["icp_generation", "lead_analysis"]:
                return self.fallback_model
            else:
                return self.primary_model
                
        except Exception as e:
            logger.error(f"Error getting model recommendation: {e}")
            return self.primary_model
    
    def log_model_usage(self, model: str, task_type: str, tokens_used: int, cost: float):
        """Log model usage for monitoring."""
        logger.info(f"Model usage - Model: {model}, Task: {task_type}, Tokens: {tokens_used}, Cost: ${cost:.4f}")
    
    def get_usage_stats(self) -> Dict:
        """Get basic usage statistics."""
        # This would be enhanced with actual tracking in a real implementation
        return {
            "total_requests": 0,
            "primary_model_usage": 0,
            "fallback_model_usage": 0,
            "total_cost": 0.0,
            "average_response_time": 0.0
        }
    
    def health_check(self) -> Dict:
        """Perform health check on model availability."""
        try:
            # Test with a simple request
            test_response = self.ai_service.generate_icp_suggestions("Technology")
            
            return {
                "status": "healthy",
                "primary_model": self.primary_model,
                "fallback_model": self.fallback_model,
                "ai_service_configured": self.ai_service.is_configured,
                "test_successful": len(test_response) > 0
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "ai_service_configured": self.ai_service.is_configured
            }
    
    def optimize_for_task(self, task_type: str) -> Dict:
        """Get optimization recommendations for a specific task."""
        recommendations = {
            "model": self.select_model(task_type, "medium"),
            "temperature": 0.7,
            "max_tokens": 1000,
            "suggestions": []
        }
        
        if task_type == "icp_generation":
            recommendations["suggestions"] = [
                "Use specific industry context",
                "Include company size information",
                "Provide current criteria for better suggestions"
            ]
        elif task_type == "lead_analysis":
            recommendations["suggestions"] = [
                "Include detailed lead information",
                "Provide comprehensive ICP data",
                "Specify analysis requirements"
            ]
        elif task_type == "filtering_prompt":
            recommendations["suggestions"] = [
                "Include all ICP criteria",
                "Specify scoring requirements",
                "Provide industry context"
            ]
        
        return recommendations


# Global instance
simple_model_manager = SimpleModelManager()
