"""
Analytics System
Advanced analytics and reporting for AI operations
"""
import logging
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import redis
from config import settings

logger = logging.getLogger(__name__)

class Analytics:
    """
    Analytics system for AI operations
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.analytics_cache = {}
        
    async def get_performance_analytics(self, start_date: datetime = None, 
                                      end_date: datetime = None) -> Dict[str, Any]:
        """Get comprehensive performance analytics"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get metrics data
            metrics_data = await self._get_metrics_data(start_date, end_date)
            
            # Calculate analytics
            analytics = {
                "summary": await self._calculate_summary_metrics(metrics_data),
                "trends": await self._calculate_trends(metrics_data),
                "performance_by_type": await self._calculate_performance_by_type(metrics_data),
                "error_analysis": await self._analyze_errors(metrics_data),
                "cost_analysis": await self._analyze_costs(metrics_data),
                "model_performance": await self._analyze_model_performance(metrics_data),
                "workflow_analytics": await self._analyze_workflows(metrics_data)
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting performance analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_icp_analytics(self, start_date: datetime = None, 
                              end_date: datetime = None) -> Dict[str, Any]:
        """Get ICP-specific analytics"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get ICP generation data
            icp_data = await self._get_icp_data(start_date, end_date)
            
            analytics = {
                "generation_stats": await self._calculate_icp_generation_stats(icp_data),
                "quality_analysis": await self._analyze_icp_quality(icp_data),
                "model_performance": await self._analyze_icp_model_performance(icp_data),
                "industry_breakdown": await self._analyze_icp_industries(icp_data),
                "success_factors": await self._analyze_icp_success_factors(icp_data)
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting ICP analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_lead_analytics(self, start_date: datetime = None, 
                               end_date: datetime = None) -> Dict[str, Any]:
        """Get lead filtering analytics"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get lead filtering data
            lead_data = await self._get_lead_data(start_date, end_date)
            
            analytics = {
                "filtering_stats": await self._calculate_lead_filtering_stats(lead_data),
                "score_distribution": await self._analyze_score_distribution(lead_data),
                "conversion_analysis": await self._analyze_lead_conversion(lead_data),
                "quality_insights": await self._analyze_lead_quality(lead_data),
                "engagement_patterns": await self._analyze_engagement_patterns(lead_data)
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting lead analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_learning_analytics(self, start_date: datetime = None, 
                                   end_date: datetime = None) -> Dict[str, Any]:
        """Get learning and adaptation analytics"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get learning data
            learning_data = await self._get_learning_data(start_date, end_date)
            
            analytics = {
                "learning_progress": await self._analyze_learning_progress(learning_data),
                "accuracy_trends": await self._analyze_accuracy_trends(learning_data),
                "feature_importance": await self._analyze_feature_importance(learning_data),
                "model_improvements": await self._analyze_model_improvements(learning_data),
                "adaptation_effectiveness": await self._analyze_adaptation_effectiveness(learning_data)
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting learning analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_cost_analytics(self, start_date: datetime = None, 
                               end_date: datetime = None) -> Dict[str, Any]:
        """Get cost analytics"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get cost data
            cost_data = await self._get_cost_data(start_date, end_date)
            
            analytics = {
                "total_costs": await self._calculate_total_costs(cost_data),
                "cost_by_model": await self._analyze_costs_by_model(cost_data),
                "cost_by_task": await self._analyze_costs_by_task(cost_data),
                "cost_trends": await self._analyze_cost_trends(cost_data),
                "optimization_opportunities": await self._identify_cost_optimizations(cost_data)
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting cost analytics: {str(e)}")
            return {"error": str(e)}
    
    async def _get_metrics_data(self, start_date: datetime, end_date: datetime) -> Dict[str, List[Dict]]:
        """Get metrics data from Redis"""
        try:
            metrics_data = {
                "requests": [],
                "workflows": [],
                "errors": [],
                "system_health": [],
                "cache": []
            }
            
            # Get all metric keys
            pattern = "metrics:*"
            keys = self.redis_client.keys(pattern)
            
            for key in keys:
                try:
                    data = self.redis_client.get(key)
                    if data:
                        metric_data = json.loads(data)
                        
                        if "timestamp" in metric_data:
                            metric_time = datetime.fromisoformat(metric_data["timestamp"])
                            
                            if start_date <= metric_time <= end_date:
                                metric_type = key.split(":")[1]
                                
                                if metric_type in metrics_data:
                                    metrics_data[metric_type].append(metric_data)
                
                except Exception as e:
                    logger.warning(f"Error processing metric {key}: {str(e)}")
            
            return metrics_data
            
        except Exception as e:
            logger.error(f"Error getting metrics data: {str(e)}")
            return {}
    
    async def _calculate_summary_metrics(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate summary metrics"""
        try:
            requests = metrics_data.get("requests", [])
            
            if not requests:
                return {"message": "No request data available"}
            
            total_requests = len(requests)
            successful_requests = sum(1 for r in requests if r.get("success", False))
            failed_requests = total_requests - successful_requests
            
            response_times = [r.get("response_time", 0) for r in requests if r.get("response_time")]
            avg_response_time = np.mean(response_times) if response_times else 0
            
            success_rate = successful_requests / total_requests if total_requests > 0 else 0
            error_rate = failed_requests / total_requests if total_requests > 0 else 0
            
            return {
                "total_requests": total_requests,
                "successful_requests": successful_requests,
                "failed_requests": failed_requests,
                "success_rate": success_rate,
                "error_rate": error_rate,
                "average_response_time": avg_response_time,
                "min_response_time": min(response_times) if response_times else 0,
                "max_response_time": max(response_times) if response_times else 0
            }
            
        except Exception as e:
            logger.error(f"Error calculating summary metrics: {str(e)}")
            return {"error": str(e)}
    
    async def _calculate_trends(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate performance trends"""
        try:
            requests = metrics_data.get("requests", [])
            
            if not requests:
                return {"message": "No request data available"}
            
            # Group by hour
            hourly_data = {}
            for request in requests:
                if "timestamp" in request:
                    hour = datetime.fromisoformat(request["timestamp"]).replace(minute=0, second=0, microsecond=0)
                    if hour not in hourly_data:
                        hourly_data[hour] = {"total": 0, "successful": 0, "response_times": []}
                    
                    hourly_data[hour]["total"] += 1
                    if request.get("success", False):
                        hourly_data[hour]["successful"] += 1
                    if request.get("response_time"):
                        hourly_data[hour]["response_times"].append(request["response_time"])
            
            # Calculate trends
            trends = []
            for hour in sorted(hourly_data.keys()):
                data = hourly_data[hour]
                success_rate = data["successful"] / data["total"] if data["total"] > 0 else 0
                avg_response_time = np.mean(data["response_times"]) if data["response_times"] else 0
                
                trends.append({
                    "hour": hour.isoformat(),
                    "total_requests": data["total"],
                    "success_rate": success_rate,
                    "average_response_time": avg_response_time
                })
            
            return {"hourly_trends": trends}
            
        except Exception as e:
            logger.error(f"Error calculating trends: {str(e)}")
            return {"error": str(e)}
    
    async def _calculate_performance_by_type(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate performance by request type"""
        try:
            requests = metrics_data.get("requests", [])
            
            if not requests:
                return {"message": "No request data available"}
            
            # Group by type
            type_data = {}
            for request in requests:
                request_type = request.get("type", "unknown")
                if request_type not in type_data:
                    type_data[request_type] = {"total": 0, "successful": 0, "response_times": []}
                
                type_data[request_type]["total"] += 1
                if request.get("success", False):
                    type_data[request_type]["successful"] += 1
                if request.get("response_time"):
                    type_data[request_type]["response_times"].append(request["response_time"])
            
            # Calculate metrics for each type
            performance_by_type = {}
            for request_type, data in type_data.items():
                success_rate = data["successful"] / data["total"] if data["total"] > 0 else 0
                avg_response_time = np.mean(data["response_times"]) if data["response_times"] else 0
                
                performance_by_type[request_type] = {
                    "total_requests": data["total"],
                    "success_rate": success_rate,
                    "average_response_time": avg_response_time
                }
            
            return performance_by_type
            
        except Exception as e:
            logger.error(f"Error calculating performance by type: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_errors(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Analyze error patterns"""
        try:
            errors = metrics_data.get("errors", [])
            
            if not errors:
                return {"message": "No error data available"}
            
            # Group errors by type
            error_types = {}
            for error in errors:
                error_type = error.get("request_type", "unknown")
                if error_type not in error_types:
                    error_types[error_type] = 0
                error_types[error_type] += 1
            
            # Get error messages
            error_messages = [error.get("error_message", "") for error in errors]
            
            return {
                "total_errors": len(errors),
                "error_by_type": error_types,
                "common_error_messages": error_messages[:10]  # Top 10
            }
            
        except Exception as e:
            logger.error(f"Error analyzing errors: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_costs(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Analyze cost patterns"""
        try:
            # This would typically come from cost tracking data
            # For now, return mock data
            return {
                "total_cost": 0.0,
                "cost_by_model": {},
                "cost_trends": [],
                "optimization_opportunities": []
            }
            
        except Exception as e:
            logger.error(f"Error analyzing costs: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_model_performance(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Analyze model performance"""
        try:
            # This would typically come from model usage data
            # For now, return mock data
            return {
                "model_usage": {},
                "model_accuracy": {},
                "model_response_times": {},
                "model_costs": {}
            }
            
        except Exception as e:
            logger.error(f"Error analyzing model performance: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_workflows(self, metrics_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Analyze workflow performance"""
        try:
            workflows = metrics_data.get("workflows", [])
            
            if not workflows:
                return {"message": "No workflow data available"}
            
            # Group by workflow type
            workflow_types = {}
            for workflow in workflows:
                workflow_type = workflow.get("type", "unknown")
                if workflow_type not in workflow_types:
                    workflow_types[workflow_type] = {
                        "total": 0, "completed": 0, "failed": 0, "durations": []
                    }
                
                workflow_types[workflow_type]["total"] += 1
                status = workflow.get("status", "unknown")
                if status == "completed":
                    workflow_types[workflow_type]["completed"] += 1
                elif status == "failed":
                    workflow_types[workflow_type]["failed"] += 1
                
                if workflow.get("duration"):
                    workflow_types[workflow_type]["durations"].append(workflow["duration"])
            
            # Calculate metrics for each type
            workflow_analytics = {}
            for workflow_type, data in workflow_types.items():
                completion_rate = data["completed"] / data["total"] if data["total"] > 0 else 0
                failure_rate = data["failed"] / data["total"] if data["total"] > 0 else 0
                avg_duration = np.mean(data["durations"]) if data["durations"] else 0
                
                workflow_analytics[workflow_type] = {
                    "total_workflows": data["total"],
                    "completion_rate": completion_rate,
                    "failure_rate": failure_rate,
                    "average_duration": avg_duration
                }
            
            return workflow_analytics
            
        except Exception as e:
            logger.error(f"Error analyzing workflows: {str(e)}")
            return {"error": str(e)}
    
    # Placeholder methods for specific analytics
    async def _get_icp_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get ICP generation data"""
        return []
    
    async def _get_lead_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get lead filtering data"""
        return []
    
    async def _get_learning_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get learning data"""
        return []
    
    async def _get_cost_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get cost data"""
        return []
    
    # Placeholder methods for specific calculations
    async def _calculate_icp_generation_stats(self, icp_data: List[Dict]) -> Dict[str, Any]:
        """Calculate ICP generation statistics"""
        return {"message": "No ICP data available"}
    
    async def _analyze_icp_quality(self, icp_data: List[Dict]) -> Dict[str, Any]:
        """Analyze ICP quality"""
        return {"message": "No ICP data available"}
    
    async def _analyze_icp_model_performance(self, icp_data: List[Dict]) -> Dict[str, Any]:
        """Analyze ICP model performance"""
        return {"message": "No ICP data available"}
    
    async def _analyze_icp_industries(self, icp_data: List[Dict]) -> Dict[str, Any]:
        """Analyze ICP industries"""
        return {"message": "No ICP data available"}
    
    async def _analyze_icp_success_factors(self, icp_data: List[Dict]) -> Dict[str, Any]:
        """Analyze ICP success factors"""
        return {"message": "No ICP data available"}
    
    async def _calculate_lead_filtering_stats(self, lead_data: List[Dict]) -> Dict[str, Any]:
        """Calculate lead filtering statistics"""
        return {"message": "No lead data available"}
    
    async def _analyze_score_distribution(self, lead_data: List[Dict]) -> Dict[str, Any]:
        """Analyze score distribution"""
        return {"message": "No lead data available"}
    
    async def _analyze_lead_conversion(self, lead_data: List[Dict]) -> Dict[str, Any]:
        """Analyze lead conversion"""
        return {"message": "No lead data available"}
    
    async def _analyze_lead_quality(self, lead_data: List[Dict]) -> Dict[str, Any]:
        """Analyze lead quality"""
        return {"message": "No lead data available"}
    
    async def _analyze_engagement_patterns(self, lead_data: List[Dict]) -> Dict[str, Any]:
        """Analyze engagement patterns"""
        return {"message": "No lead data available"}
    
    async def _analyze_learning_progress(self, learning_data: List[Dict]) -> Dict[str, Any]:
        """Analyze learning progress"""
        return {"message": "No learning data available"}
    
    async def _analyze_accuracy_trends(self, learning_data: List[Dict]) -> Dict[str, Any]:
        """Analyze accuracy trends"""
        return {"message": "No learning data available"}
    
    async def _analyze_feature_importance(self, learning_data: List[Dict]) -> Dict[str, Any]:
        """Analyze feature importance"""
        return {"message": "No learning data available"}
    
    async def _analyze_model_improvements(self, learning_data: List[Dict]) -> Dict[str, Any]:
        """Analyze model improvements"""
        return {"message": "No learning data available"}
    
    async def _analyze_adaptation_effectiveness(self, learning_data: List[Dict]) -> Dict[str, Any]:
        """Analyze adaptation effectiveness"""
        return {"message": "No learning data available"}
    
    async def _calculate_total_costs(self, cost_data: List[Dict]) -> Dict[str, Any]:
        """Calculate total costs"""
        return {"message": "No cost data available"}
    
    async def _analyze_costs_by_model(self, cost_data: List[Dict]) -> Dict[str, Any]:
        """Analyze costs by model"""
        return {"message": "No cost data available"}
    
    async def _analyze_costs_by_task(self, cost_data: List[Dict]) -> Dict[str, Any]:
        """Analyze costs by task"""
        return {"message": "No cost data available"}
    
    async def _analyze_cost_trends(self, cost_data: List[Dict]) -> Dict[str, Any]:
        """Analyze cost trends"""
        return {"message": "No cost data available"}
    
    async def _identify_cost_optimizations(self, cost_data: List[Dict]) -> Dict[str, Any]:
        """Identify cost optimization opportunities"""
        return {"message": "No cost data available"}
