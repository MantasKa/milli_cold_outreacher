"""
Multi-Model Manager
Manages multiple AI models and handles model selection, validation, and fallbacks
"""
import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import time
import random
from enum import Enum
import redis
from config import settings

logger = logging.getLogger(__name__)

class ModelType(Enum):
    """Enumeration of available model types"""
    GPT5 = "gpt-5"
    GPT4 = "gpt-4"
    GPT35 = "gpt-3.5-turbo"
    CLAUDE_3_SONNET = "claude-3-5-sonnet-20241022"
    CLAUDE_3_HAIKU = "claude-3-5-haiku-20241022"
    CLAUDE_3_OPUS = "claude-3-5-opus-20241022"

class ModelStatus(Enum):
    """Model status enumeration"""
    ACTIVE = "active"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    RATE_LIMITED = "rate_limited"

class MultiModelManager:
    """
    Multi-Model Manager that handles model selection, validation, and fallbacks
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.model_status = {}
        self.model_performance = {}
        self.model_costs = {}
        self.request_history = []
        
        # Initialize model configurations
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize model configurations and status"""
        self.model_configs = {
            ModelType.GPT5: {
                "name": "GPT-5",
                "provider": "openai",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.06,  # Estimated
                "status": ModelStatus.ACTIVE,
                "priority": 0  # Highest priority
            },
            ModelType.GPT4: {
                "name": "GPT-4",
                "provider": "openai",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.03,
                "status": ModelStatus.ACTIVE,
                "priority": 1
            },
            ModelType.GPT35: {
                "name": "GPT-3.5 Turbo",
                "provider": "openai",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.002,
                "status": ModelStatus.ACTIVE,
                "priority": 2
            },
            ModelType.CLAUDE_3_SONNET: {
                "name": "Claude 3 Sonnet",
                "provider": "anthropic",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.015,
                "status": ModelStatus.ACTIVE,
                "priority": 1
            },
            ModelType.CLAUDE_3_HAIKU: {
                "name": "Claude 3 Haiku",
                "provider": "anthropic",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.00025,
                "status": ModelStatus.ACTIVE,
                "priority": 3
            },
            ModelType.CLAUDE_3_OPUS: {
                "name": "Claude 3 Opus",
                "provider": "anthropic",
                "max_tokens": 4000,
                "cost_per_1k_tokens": 0.075,
                "status": ModelStatus.ACTIVE,
                "priority": 1
            }
        }
    
    async def select_best_model(self, task_type: str, requirements: Dict[str, Any] = None) -> ModelType:
        """
        Select the best model for a given task
        
        Args:
            task_type: Type of task (e.g., 'icp_generation', 'lead_filtering')
            requirements: Additional requirements (e.g., speed, accuracy, cost)
            
        Returns:
            Selected model type
        """
        try:
            # Get available models
            available_models = self._get_available_models()
            
            if not available_models:
                raise Exception("No models available")
            
            # Filter by task requirements
            suitable_models = self._filter_models_by_requirements(available_models, requirements)
            
            if not suitable_models:
                # Fallback to any available model
                suitable_models = available_models
            
            # Select based on priority and performance
            selected_model = self._select_by_priority_and_performance(suitable_models, task_type)
            
            logger.info(f"Selected model {selected_model.value} for task {task_type}")
            return selected_model
            
        except Exception as e:
            logger.error(f"Error selecting model: {str(e)}")
            # Return fallback model
            return ModelType.GPT35
    
    def _get_available_models(self) -> List[ModelType]:
        """Get list of available models"""
        available = []
        for model_type, config in self.model_configs.items():
            if config["status"] in [ModelStatus.ACTIVE, ModelStatus.DEGRADED]:
                available.append(model_type)
        return available
    
    def _filter_models_by_requirements(self, models: List[ModelType], requirements: Dict[str, Any]) -> List[ModelType]:
        """Filter models based on requirements"""
        if not requirements:
            return models
        
        filtered = []
        for model_type in models:
            config = self.model_configs[model_type]
            
            # Check max tokens requirement
            if "max_tokens" in requirements:
                if config["max_tokens"] < requirements["max_tokens"]:
                    continue
            
            # Check cost requirement
            if "max_cost" in requirements:
                if config["cost_per_1k_tokens"] > requirements["max_cost"]:
                    continue
            
            # Check speed requirement
            if "speed" in requirements:
                if requirements["speed"] == "fast" and model_type in [ModelType.CLAUDE_3_OPUS, ModelType.GPT4]:
                    continue
            
            filtered.append(model_type)
        
        return filtered
    
    def _select_by_priority_and_performance(self, models: List[ModelType], task_type: str) -> ModelType:
        """Select model based on priority and performance"""
        # Sort by priority first
        models.sort(key=lambda m: self.model_configs[m]["priority"])
        
        # Then consider performance for this task type
        best_model = models[0]
        best_score = self._calculate_model_score(best_model, task_type)
        
        for model in models[1:]:
            score = self._calculate_model_score(model, task_type)
            if score > best_score:
                best_model = model
                best_score = score
        
        return best_model
    
    def _calculate_model_score(self, model_type: ModelType, task_type: str) -> float:
        """Calculate model score for a specific task"""
        config = self.model_configs[model_type]
        base_score = 1.0
        
        # Adjust for status
        if config["status"] == ModelStatus.DEGRADED:
            base_score *= 0.7
        elif config["status"] == ModelStatus.RATE_LIMITED:
            base_score *= 0.5
        
        # Adjust for task type performance
        task_performance = self.model_performance.get(f"{model_type.value}_{task_type}", 0.8)
        base_score *= task_performance
        
        # Adjust for recent performance
        recent_performance = self._get_recent_performance(model_type)
        base_score *= recent_performance
        
        return base_score
    
    def _get_recent_performance(self, model_type: ModelType) -> float:
        """Get recent performance score for a model"""
        recent_requests = [
            req for req in self.request_history
            if req["model"] == model_type.value and req["timestamp"] > time.time() - 3600
        ]
        
        if not recent_requests:
            return 0.8  # Default score
        
        success_rate = sum(1 for req in recent_requests if req["success"]) / len(recent_requests)
        avg_response_time = sum(req["response_time"] for req in recent_requests) / len(recent_requests)
        
        # Normalize response time (assume 30s is max acceptable)
        time_score = max(0, 1 - (avg_response_time / 30))
        
        return (success_rate + time_score) / 2
    
    async def validate_model_response(self, model_type: ModelType, response: str, expected_format: str = "json") -> Dict[str, Any]:
        """
        Validate model response
        
        Args:
            model_type: Type of model that generated the response
            response: The response to validate
            expected_format: Expected format (json, text, etc.)
            
        Returns:
            Validation result dictionary
        """
        try:
            validation_result = {
                "is_valid": True,
                "confidence": 1.0,
                "issues": [],
                "suggestions": []
            }
            
            # Check format
            if expected_format == "json":
                try:
                    json.loads(response)
                except json.JSONDecodeError:
                    validation_result["is_valid"] = False
                    validation_result["issues"].append("Invalid JSON format")
                    validation_result["confidence"] = 0.3
            
            # Check length
            if len(response) < 10:
                validation_result["issues"].append("Response too short")
                validation_result["confidence"] *= 0.7
            
            # Check for common issues
            if "error" in response.lower():
                validation_result["issues"].append("Response contains error message")
                validation_result["confidence"] *= 0.5
            
            # Update model performance
            self._update_model_performance(model_type, validation_result)
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating response: {str(e)}")
            return {
                "is_valid": False,
                "confidence": 0.0,
                "issues": [str(e)],
                "suggestions": []
            }
    
    def _update_model_performance(self, model_type: ModelType, validation_result: Dict[str, Any]):
        """Update model performance metrics"""
        task_key = f"{model_type.value}_general"
        
        if task_key not in self.model_performance:
            self.model_performance[task_key] = 0.8
        
        # Update performance based on validation
        current_performance = self.model_performance[task_key]
        validation_score = validation_result["confidence"]
        
        # Exponential moving average
        alpha = 0.1
        new_performance = alpha * validation_score + (1 - alpha) * current_performance
        self.model_performance[task_key] = new_performance
    
    async def handle_model_failure(self, model_type: ModelType, error: Exception) -> ModelType:
        """
        Handle model failure and select fallback
        
        Args:
            model_type: The failed model
            error: The error that occurred
            
        Returns:
            Fallback model type
        """
        try:
            # Update model status
            self.model_configs[model_type]["status"] = ModelStatus.DEGRADED
            
            # Log the failure
            self.request_history.append({
                "model": model_type.value,
                "timestamp": time.time(),
                "success": False,
                "error": str(error),
                "response_time": 0
            })
            
            # Select fallback model
            available_models = self._get_available_models()
            if available_models:
                fallback = available_models[0]
                logger.info(f"Switching to fallback model: {fallback.value}")
                return fallback
            else:
                raise Exception("No fallback models available")
                
        except Exception as e:
            logger.error(f"Error handling model failure: {str(e)}")
            raise
    
    async def get_model_analytics(self) -> Dict[str, Any]:
        """Get analytics about model usage and performance"""
        try:
            analytics = {
                "total_requests": len(self.request_history),
                "success_rate": 0,
                "average_response_time": 0,
                "model_usage": {},
                "cost_analysis": {},
                "performance_by_model": {}
            }
            
            if self.request_history:
                successful_requests = [req for req in self.request_history if req["success"]]
                analytics["success_rate"] = len(successful_requests) / len(self.request_history)
                analytics["average_response_time"] = sum(req["response_time"] for req in successful_requests) / len(successful_requests)
                
                # Model usage
                for req in self.request_history:
                    model = req["model"]
                    if model not in analytics["model_usage"]:
                        analytics["model_usage"][model] = 0
                    analytics["model_usage"][model] += 1
                
                # Performance by model
                for model_type in ModelType:
                    model_requests = [req for req in self.request_history if req["model"] == model_type.value]
                    if model_requests:
                        model_successful = [req for req in model_requests if req["success"]]
                        analytics["performance_by_model"][model_type.value] = {
                            "total_requests": len(model_requests),
                            "success_rate": len(model_successful) / len(model_requests),
                            "average_response_time": sum(req["response_time"] for req in model_successful) / len(model_successful) if model_successful else 0
                        }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting model analytics: {str(e)}")
            return {"error": str(e)}
    
    async def reset_model_status(self, model_type: ModelType):
        """Reset model status to active"""
        self.model_configs[model_type]["status"] = ModelStatus.ACTIVE
        logger.info(f"Reset model {model_type.value} status to active")
    
    async def update_model_priority(self, model_type: ModelType, priority: int):
        """Update model priority"""
        self.model_configs[model_type]["priority"] = priority
        logger.info(f"Updated model {model_type.value} priority to {priority}")
