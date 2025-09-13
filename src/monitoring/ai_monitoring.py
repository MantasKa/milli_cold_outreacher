"""
AI Monitoring System
Comprehensive monitoring for AI operations
"""
import logging
import time
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import psutil
import redis
from config import settings

logger = logging.getLogger(__name__)

class AIMonitoring:
    """
    AI Monitoring system for tracking performance, errors, and system health
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.metrics = {}
        self.alerts = []
        self.health_checks = []
        
        # Initialize monitoring
        self._initialize_monitoring()
    
    def _initialize_monitoring(self):
        """Initialize monitoring system"""
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Initialize metrics
        self.metrics = {
            "requests_total": 0,
            "requests_successful": 0,
            "requests_failed": 0,
            "average_response_time": 0.0,
            "error_rate": 0.0,
            "system_cpu_usage": 0.0,
            "system_memory_usage": 0.0,
            "redis_connections": 0,
            "active_workflows": 0,
            "cache_hit_rate": 0.0
        }
    
    async def start_monitoring(self):
        """Start the monitoring system"""
        logger.info("Starting AI monitoring system")
        
        # Start background monitoring tasks
        asyncio.create_task(self._monitor_system_health())
        asyncio.create_task(self._monitor_performance_metrics())
        asyncio.create_task(self._monitor_error_rates())
        asyncio.create_task(self._monitor_cache_performance())
        asyncio.create_task(self._cleanup_old_metrics())
        
        logger.info("AI monitoring system started")
    
    async def stop_monitoring(self):
        """Stop the monitoring system"""
        logger.info("Stopping AI monitoring system")
        
        # Cancel monitoring tasks
        for task in asyncio.all_tasks():
            if task.get_name().startswith("monitor_"):
                task.cancel()
        
        logger.info("AI monitoring system stopped")
    
    async def record_request(self, request_type: str, success: bool, response_time: float, 
                           error_message: str = None):
        """Record a request for monitoring"""
        try:
            # Update metrics
            self.metrics["requests_total"] += 1
            
            if success:
                self.metrics["requests_successful"] += 1
            else:
                self.metrics["requests_failed"] += 1
                if error_message:
                    await self._record_error(request_type, error_message)
            
            # Update average response time
            total_requests = self.metrics["requests_total"]
            current_avg = self.metrics["average_response_time"]
            self.metrics["average_response_time"] = (
                (current_avg * (total_requests - 1) + response_time) / total_requests
            )
            
            # Update error rate
            self.metrics["error_rate"] = (
                self.metrics["requests_failed"] / self.metrics["requests_total"]
            )
            
            # Store in Redis
            await self._store_metric("request", {
                "type": request_type,
                "success": success,
                "response_time": response_time,
                "timestamp": datetime.now().isoformat(),
                "error_message": error_message
            })
            
        except Exception as e:
            logger.error(f"Error recording request: {str(e)}")
    
    async def record_workflow(self, workflow_id: str, workflow_type: str, 
                            status: str, duration: float, error_message: str = None):
        """Record a workflow execution"""
        try:
            # Update active workflows count
            if status == "running":
                self.metrics["active_workflows"] += 1
            elif status in ["completed", "failed"]:
                self.metrics["active_workflows"] = max(0, self.metrics["active_workflows"] - 1)
            
            # Store workflow data
            await self._store_metric("workflow", {
                "workflow_id": workflow_id,
                "type": workflow_type,
                "status": status,
                "duration": duration,
                "timestamp": datetime.now().isoformat(),
                "error_message": error_message
            })
            
        except Exception as e:
            logger.error(f"Error recording workflow: {str(e)}")
    
    async def record_model_usage(self, model_name: str, task_type: str, 
                               success: bool, response_time: float, cost: float = 0.0):
        """Record model usage for monitoring"""
        try:
            # Store model usage data
            await self._store_metric("model_usage", {
                "model_name": model_name,
                "task_type": task_type,
                "success": success,
                "response_time": response_time,
                "cost": cost,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error recording model usage: {str(e)}")
    
    async def record_cache_operation(self, operation: str, hit: bool, key: str = None):
        """Record cache operations"""
        try:
            # Update cache hit rate
            if "cache_operations" not in self.metrics:
                self.metrics["cache_operations"] = {"hits": 0, "misses": 0}
            
            if hit:
                self.metrics["cache_operations"]["hits"] += 1
            else:
                self.metrics["cache_operations"]["misses"] += 1
            
            total_ops = (self.metrics["cache_operations"]["hits"] + 
                        self.metrics["cache_operations"]["misses"])
            
            if total_ops > 0:
                self.metrics["cache_hit_rate"] = (
                    self.metrics["cache_operations"]["hits"] / total_ops
                )
            
            # Store cache operation
            await self._store_metric("cache", {
                "operation": operation,
                "hit": hit,
                "key": key,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error recording cache operation: {str(e)}")
    
    async def _monitor_system_health(self):
        """Monitor system health metrics"""
        while True:
            try:
                # CPU usage
                self.metrics["system_cpu_usage"] = psutil.cpu_percent(interval=1)
                
                # Memory usage
                memory = psutil.virtual_memory()
                self.metrics["system_memory_usage"] = memory.percent
                
                # Redis connections
                try:
                    info = self.redis_client.info()
                    self.metrics["redis_connections"] = info.get("connected_clients", 0)
                except Exception as e:
                    logger.warning(f"Could not get Redis info: {str(e)}")
                    self.metrics["redis_connections"] = 0
                
                # Check for alerts
                await self._check_system_alerts()
                
                # Store system metrics
                await self._store_metric("system_health", {
                    "cpu_usage": self.metrics["system_cpu_usage"],
                    "memory_usage": self.metrics["system_memory_usage"],
                    "redis_connections": self.metrics["redis_connections"],
                    "timestamp": datetime.now().isoformat()
                })
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error monitoring system health: {str(e)}")
                await asyncio.sleep(60)  # Wait longer on error
    
    async def _monitor_performance_metrics(self):
        """Monitor performance metrics"""
        while True:
            try:
                # Calculate performance metrics
                await self._calculate_performance_metrics()
                
                # Store performance data
                await self._store_metric("performance", {
                    "requests_total": self.metrics["requests_total"],
                    "requests_successful": self.metrics["requests_successful"],
                    "requests_failed": self.metrics["requests_failed"],
                    "average_response_time": self.metrics["average_response_time"],
                    "error_rate": self.metrics["error_rate"],
                    "active_workflows": self.metrics["active_workflows"],
                    "timestamp": datetime.now().isoformat()
                })
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error monitoring performance: {str(e)}")
                await asyncio.sleep(120)  # Wait longer on error
    
    async def _monitor_error_rates(self):
        """Monitor error rates and generate alerts"""
        while True:
            try:
                # Check error rate
                if self.metrics["requests_total"] > 0:
                    error_rate = self.metrics["error_rate"]
                    
                    if error_rate > 0.1:  # 10% error rate threshold
                        await self._create_alert(
                            "high_error_rate",
                            f"Error rate is {error_rate:.1%}",
                            "warning"
                        )
                    
                    if error_rate > 0.2:  # 20% error rate threshold
                        await self._create_alert(
                            "critical_error_rate",
                            f"Error rate is {error_rate:.1%}",
                            "critical"
                        )
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Error monitoring error rates: {str(e)}")
                await asyncio.sleep(600)  # Wait longer on error
    
    async def _monitor_cache_performance(self):
        """Monitor cache performance"""
        while True:
            try:
                # Get cache statistics
                try:
                    info = self.redis_client.info()
                    keyspace_hits = info.get("keyspace_hits", 0)
                    keyspace_misses = info.get("keyspace_misses", 0)
                    
                    if keyspace_hits + keyspace_misses > 0:
                        hit_rate = keyspace_hits / (keyspace_hits + keyspace_misses)
                        
                        if hit_rate < 0.8:  # 80% hit rate threshold
                            await self._create_alert(
                                "low_cache_hit_rate",
                                f"Cache hit rate is {hit_rate:.1%}",
                                "warning"
                            )
                
                except Exception as e:
                    logger.warning(f"Could not get cache statistics: {str(e)}")
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Error monitoring cache performance: {str(e)}")
                await asyncio.sleep(600)  # Wait longer on error
    
    async def _cleanup_old_metrics(self):
        """Clean up old metrics data"""
        while True:
            try:
                # Clean up metrics older than 7 days
                cutoff_date = datetime.now() - timedelta(days=7)
                
                # Get all metric keys
                pattern = "metrics:*"
                keys = self.redis_client.keys(pattern)
                
                for key in keys:
                    try:
                        # Get metric data
                        data = self.redis_client.get(key)
                        if data:
                            import json
                            metric_data = json.loads(data)
                            
                            # Check if metric is old
                            if "timestamp" in metric_data:
                                metric_time = datetime.fromisoformat(metric_data["timestamp"])
                                if metric_time < cutoff_date:
                                    self.redis_client.delete(key)
                    
                    except Exception as e:
                        logger.warning(f"Error cleaning up metric {key}: {str(e)}")
                
                await asyncio.sleep(3600)  # Clean up every hour
                
            except Exception as e:
                logger.error(f"Error cleaning up old metrics: {str(e)}")
                await asyncio.sleep(7200)  # Wait longer on error
    
    async def _check_system_alerts(self):
        """Check for system alerts"""
        try:
            # CPU usage alert
            if self.metrics["system_cpu_usage"] > 80:
                await self._create_alert(
                    "high_cpu_usage",
                    f"CPU usage is {self.metrics['system_cpu_usage']:.1f}%",
                    "warning"
                )
            
            # Memory usage alert
            if self.metrics["system_memory_usage"] > 80:
                await self._create_alert(
                    "high_memory_usage",
                    f"Memory usage is {self.metrics['system_memory_usage']:.1f}%",
                    "warning"
                )
            
            # Redis connection alert
            if self.metrics["redis_connections"] > 100:
                await self._create_alert(
                    "high_redis_connections",
                    f"Redis connections: {self.metrics['redis_connections']}",
                    "warning"
                )
            
        except Exception as e:
            logger.error(f"Error checking system alerts: {str(e)}")
    
    async def _create_alert(self, alert_type: str, message: str, severity: str):
        """Create an alert"""
        try:
            alert = {
                "type": alert_type,
                "message": message,
                "severity": severity,
                "timestamp": datetime.now().isoformat(),
                "resolved": False
            }
            
            # Store alert
            alert_key = f"alert:{alert_type}:{int(time.time())}"
            self.redis_client.setex(alert_key, 86400 * 7, json.dumps(alert))  # Keep for 7 days
            
            # Add to alerts list
            self.alerts.append(alert)
            
            # Log alert
            if severity == "critical":
                logger.critical(f"ALERT: {message}")
            elif severity == "warning":
                logger.warning(f"ALERT: {message}")
            else:
                logger.info(f"ALERT: {message}")
            
        except Exception as e:
            logger.error(f"Error creating alert: {str(e)}")
    
    async def _record_error(self, request_type: str, error_message: str):
        """Record an error for monitoring"""
        try:
            error_data = {
                "request_type": request_type,
                "error_message": error_message,
                "timestamp": datetime.now().isoformat()
            }
            
            await self._store_metric("error", error_data)
            
        except Exception as e:
            logger.error(f"Error recording error: {str(e)}")
    
    async def _store_metric(self, metric_type: str, data: Dict[str, Any]):
        """Store a metric in Redis"""
        try:
            metric_key = f"metrics:{metric_type}:{int(time.time())}"
            self.redis_client.setex(metric_key, 86400 * 7, json.dumps(data))  # Keep for 7 days
            
        except Exception as e:
            logger.error(f"Error storing metric: {str(e)}")
    
    async def _calculate_performance_metrics(self):
        """Calculate performance metrics"""
        try:
            # Get recent metrics from Redis
            pattern = "metrics:request:*"
            keys = self.redis_client.keys(pattern)
            
            if not keys:
                return
            
            # Get metrics from last hour
            cutoff_time = int(time.time()) - 3600
            recent_metrics = []
            
            for key in keys:
                try:
                    data = self.redis_client.get(key)
                    if data:
                        metric_data = json.loads(data)
                        if "timestamp" in metric_data:
                            metric_time = datetime.fromisoformat(metric_data["timestamp"])
                            if metric_time > datetime.fromtimestamp(cutoff_time):
                                recent_metrics.append(metric_data)
                except Exception as e:
                    logger.warning(f"Error processing metric {key}: {str(e)}")
            
            if recent_metrics:
                # Calculate metrics
                total_requests = len(recent_metrics)
                successful_requests = sum(1 for m in recent_metrics if m.get("success", False))
                failed_requests = total_requests - successful_requests
                
                if total_requests > 0:
                    success_rate = successful_requests / total_requests
                    error_rate = failed_requests / total_requests
                    
                    # Update metrics
                    self.metrics["requests_total"] = total_requests
                    self.metrics["requests_successful"] = successful_requests
                    self.metrics["requests_failed"] = failed_requests
                    self.metrics["error_rate"] = error_rate
                    
                    # Calculate average response time
                    response_times = [m.get("response_time", 0) for m in recent_metrics if m.get("response_time")]
                    if response_times:
                        self.metrics["average_response_time"] = sum(response_times) / len(response_times)
            
        except Exception as e:
            logger.error(f"Error calculating performance metrics: {str(e)}")
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        return self.metrics.copy()
    
    async def get_alerts(self, severity: str = None) -> List[Dict[str, Any]]:
        """Get alerts, optionally filtered by severity"""
        try:
            if severity:
                return [alert for alert in self.alerts if alert.get("severity") == severity]
            return self.alerts.copy()
            
        except Exception as e:
            logger.error(f"Error getting alerts: {str(e)}")
            return []
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get overall health status"""
        try:
            health_status = {
                "overall_status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "metrics": self.metrics.copy(),
                "alerts": len(self.alerts),
                "critical_alerts": len([a for a in self.alerts if a.get("severity") == "critical"]),
                "warning_alerts": len([a for a in self.alerts if a.get("severity") == "warning"])
            }
            
            # Determine overall status
            if health_status["critical_alerts"] > 0:
                health_status["overall_status"] = "critical"
            elif health_status["warning_alerts"] > 0:
                health_status["overall_status"] = "warning"
            
            return health_status
            
        except Exception as e:
            logger.error(f"Error getting health status: {str(e)}")
            return {
                "overall_status": "error",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    async def resolve_alert(self, alert_type: str, timestamp: str):
        """Resolve an alert"""
        try:
            # Find and resolve alert
            for alert in self.alerts:
                if (alert.get("type") == alert_type and 
                    alert.get("timestamp") == timestamp):
                    alert["resolved"] = True
                    alert["resolved_at"] = datetime.now().isoformat()
                    break
            
            logger.info(f"Resolved alert: {alert_type}")
            
        except Exception as e:
            logger.error(f"Error resolving alert: {str(e)}")
    
    async def export_metrics(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Export metrics for a date range"""
        try:
            # Get metrics from Redis for the date range
            pattern = "metrics:*"
            keys = self.redis_client.keys(pattern)
            
            metrics_data = {
                "requests": [],
                "workflows": [],
                "errors": [],
                "system_health": [],
                "cache": []
            }
            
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
            logger.error(f"Error exporting metrics: {str(e)}")
            return {"error": str(e)}
