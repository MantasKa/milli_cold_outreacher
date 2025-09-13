"""
AI Orchestrator
Coordinates all AI agents and manages the overall AI workflow
"""
import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import redis
from config import settings

# Import AI components
from .advanced_icp_agent import AdvancedICPGenerationAgent
from .lead_filtering_agent import IntelligentLeadFilteringAgent
from .multi_model_manager import MultiModelManager
from .prompt_engineering import PromptEngineer
from .context_enhancer import ContextEnhancer
from .adaptive_scoring import AdaptiveScoring
from .performance_learning import PerformanceLearning

logger = logging.getLogger(__name__)

class AIOrchestrator:
    """
    AI Orchestrator that coordinates all AI agents and manages workflows
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        
        # Initialize AI components
        self.icp_agent = AdvancedICPGenerationAgent()
        self.lead_filtering_agent = IntelligentLeadFilteringAgent()
        self.model_manager = MultiModelManager()
        self.prompt_engineer = PromptEngineer()
        self.context_enhancer = ContextEnhancer()
        self.adaptive_scoring = AdaptiveScoring()
        self.performance_learning = PerformanceLearning()
        
        # Workflow state
        self.active_workflows = {}
        self.workflow_history = []
        
        # Performance tracking
        self.performance_metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "average_response_time": 0,
            "cost_tracking": {}
        }
    
    async def generate_icp_workflow(self, company_info: Dict[str, Any], 
                                  requirements: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Complete ICP generation workflow
        
        Args:
            company_info: Company information
            requirements: Additional requirements
            
        Returns:
            Complete ICP generation result
        """
        workflow_id = f"icp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Start workflow
            self.active_workflows[workflow_id] = {
                "type": "icp_generation",
                "status": "running",
                "start_time": start_time.isoformat(),
                "steps": []
            }
            
            # Step 1: Enhance context
            logger.info(f"Workflow {workflow_id}: Enhancing company context")
            enhanced_context = await self.context_enhancer.enhance_company_context(company_info)
            self._log_workflow_step(workflow_id, "context_enhancement", "completed", enhanced_context)
            
            # Step 2: Generate prompt
            logger.info(f"Workflow {workflow_id}: Generating optimized prompt")
            prompt = self.prompt_engineer.generate_prompt(
                "icp_generation",
                company_name=enhanced_context.get("name", ""),
                industry=enhanced_context.get("industry", ""),
                company_size=enhanced_context.get("size", ""),
                location=enhanced_context.get("location", ""),
                description=enhanced_context.get("description", ""),
                website=enhanced_context.get("website", "")
            )
            self._log_workflow_step(workflow_id, "prompt_generation", "completed", {"prompt_length": len(prompt)})
            
            # Step 3: Select best model
            logger.info(f"Workflow {workflow_id}: Selecting best model")
            selected_model = await self.model_manager.select_best_model(
                "icp_generation", requirements
            )
            self._log_workflow_step(workflow_id, "model_selection", "completed", {"model": selected_model.value})
            
            # Step 4: Generate ICP
            logger.info(f"Workflow {workflow_id}: Generating ICP")
            icp_result = await self.icp_agent.generate_icp(enhanced_context)
            self._log_workflow_step(workflow_id, "icp_generation", "completed", icp_result)
            
            # Step 5: Score ICP quality
            logger.info(f"Workflow {workflow_id}: Scoring ICP quality")
            quality_score = await self.adaptive_scoring.score_icp_quality(icp_result)
            self._log_workflow_step(workflow_id, "quality_scoring", "completed", quality_score)
            
            # Step 6: Validate with secondary model
            logger.info(f"Workflow {workflow_id}: Validating with secondary model")
            validation_result = await self.model_manager.validate_model_response(
                selected_model, json.dumps(icp_result), "json"
            )
            self._log_workflow_step(workflow_id, "validation", "completed", validation_result)
            
            # Compile final result
            final_result = {
                "workflow_id": workflow_id,
                "icp_profile": icp_result,
                "quality_score": quality_score,
                "validation_result": validation_result,
                "enhanced_context": enhanced_context,
                "model_used": selected_model.value,
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "steps_completed": len(self.active_workflows[workflow_id]["steps"]),
                    "success": True
                }
            }
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "completed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["result"] = final_result
            
            # Record performance
            await self.performance_learning.record_performance(
                "icp_generation",
                enhanced_context,
                icp_result,
                {"quality_score": quality_score["quality_score"]}
            )
            
            # Update metrics
            self._update_performance_metrics(workflow_id, True, final_result["workflow_metrics"]["total_time"])
            
            logger.info(f"Workflow {workflow_id} completed successfully")
            return final_result
            
        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "failed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["error"] = str(e)
            
            # Update metrics
            self._update_performance_metrics(workflow_id, False, 0)
            
            return {
                "workflow_id": workflow_id,
                "error": str(e),
                "status": "failed",
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "success": False
                }
            }
    
    async def filter_leads_workflow(self, leads: List[Dict[str, Any]], 
                                  icp_profile: Dict[str, Any],
                                  requirements: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Complete lead filtering workflow
        
        Args:
            leads: List of leads to filter
            icp_profile: ICP profile to match against
            requirements: Additional requirements
            
        Returns:
            Complete lead filtering result
        """
        workflow_id = f"lead_filtering_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Start workflow
            self.active_workflows[workflow_id] = {
                "type": "lead_filtering",
                "status": "running",
                "start_time": start_time.isoformat(),
                "steps": []
            }
            
            # Step 1: Enhance ICP context
            logger.info(f"Workflow {workflow_id}: Enhancing ICP context")
            enhanced_icp = await self.context_enhancer.enhance_company_context(icp_profile)
            self._log_workflow_step(workflow_id, "icp_enhancement", "completed", enhanced_icp)
            
            # Step 2: Enhance lead contexts
            logger.info(f"Workflow {workflow_id}: Enhancing lead contexts")
            enhanced_leads = []
            for lead in leads:
                enhanced_lead = await self.context_enhancer.enhance_lead_context(lead, enhanced_icp)
                enhanced_leads.append(enhanced_lead)
            self._log_workflow_step(workflow_id, "lead_enhancement", "completed", {"leads_processed": len(enhanced_leads)})
            
            # Step 3: Score leads adaptively
            logger.info(f"Workflow {workflow_id}: Scoring leads adaptively")
            scored_leads = []
            for lead in enhanced_leads:
                score_result = await self.adaptive_scoring.score_lead_adaptive(lead, enhanced_icp)
                lead["adaptive_score"] = score_result
                scored_leads.append(lead)
            self._log_workflow_step(workflow_id, "adaptive_scoring", "completed", {"leads_scored": len(scored_leads)})
            
            # Step 4: Filter leads
            logger.info(f"Workflow {workflow_id}: Filtering leads")
            filtered_leads = await self.lead_filtering_agent.filter_leads(scored_leads, enhanced_icp)
            self._log_workflow_step(workflow_id, "lead_filtering", "completed", {"leads_filtered": len(filtered_leads)})
            
            # Step 5: Get insights
            logger.info(f"Workflow {workflow_id}: Generating insights")
            insights = await self.lead_filtering_agent.get_lead_insights(filtered_leads)
            self._log_workflow_step(workflow_id, "insights_generation", "completed", insights)
            
            # Compile final result
            final_result = {
                "workflow_id": workflow_id,
                "filtered_leads": filtered_leads,
                "insights": insights,
                "enhanced_icp": enhanced_icp,
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "steps_completed": len(self.active_workflows[workflow_id]["steps"]),
                    "success": True,
                    "leads_processed": len(leads),
                    "leads_filtered": len(filtered_leads),
                    "filter_rate": len(filtered_leads) / len(leads) if leads else 0
                }
            }
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "completed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["result"] = final_result
            
            # Record performance
            await self.performance_learning.record_performance(
                "lead_filtering",
                {"leads": leads, "icp": icp_profile},
                {"filtered_leads": filtered_leads},
                {"conversion_rate": final_result["workflow_metrics"]["filter_rate"]}
            )
            
            # Update metrics
            self._update_performance_metrics(workflow_id, True, final_result["workflow_metrics"]["total_time"])
            
            logger.info(f"Workflow {workflow_id} completed successfully")
            return final_result
            
        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "failed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["error"] = str(e)
            
            # Update metrics
            self._update_performance_metrics(workflow_id, False, 0)
            
            return {
                "workflow_id": workflow_id,
                "error": str(e),
                "status": "failed",
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "success": False
                }
            }
    
    async def batch_icp_generation(self, companies: List[Dict[str, Any]], 
                                 requirements: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Batch ICP generation for multiple companies
        
        Args:
            companies: List of company information
            requirements: Additional requirements
            
        Returns:
            Batch generation result
        """
        workflow_id = f"batch_icp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Start workflow
            self.active_workflows[workflow_id] = {
                "type": "batch_icp_generation",
                "status": "running",
                "start_time": start_time.isoformat(),
                "steps": []
            }
            
            # Process companies in parallel
            logger.info(f"Workflow {workflow_id}: Processing {len(companies)} companies")
            tasks = [self.generate_icp_workflow(company, requirements) for company in companies]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Separate successful and failed results
            successful_results = [r for r in results if isinstance(r, dict) and r.get("status") != "failed"]
            failed_results = [r for r in results if isinstance(r, dict) and r.get("status") == "failed"]
            exceptions = [r for r in results if isinstance(r, Exception)]
            
            self._log_workflow_step(workflow_id, "batch_processing", "completed", {
                "total_companies": len(companies),
                "successful": len(successful_results),
                "failed": len(failed_results),
                "exceptions": len(exceptions)
            })
            
            # Compile final result
            final_result = {
                "workflow_id": workflow_id,
                "successful_results": successful_results,
                "failed_results": failed_results,
                "exceptions": [str(e) for e in exceptions],
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "total_companies": len(companies),
                    "success_rate": len(successful_results) / len(companies) if companies else 0,
                    "success": True
                }
            }
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "completed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["result"] = final_result
            
            # Update metrics
            self._update_performance_metrics(workflow_id, True, final_result["workflow_metrics"]["total_time"])
            
            logger.info(f"Workflow {workflow_id} completed successfully")
            return final_result
            
        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            
            # Update workflow status
            self.active_workflows[workflow_id]["status"] = "failed"
            self.active_workflows[workflow_id]["end_time"] = datetime.now().isoformat()
            self.active_workflows[workflow_id]["error"] = str(e)
            
            # Update metrics
            self._update_performance_metrics(workflow_id, False, 0)
            
            return {
                "workflow_id": workflow_id,
                "error": str(e),
                "status": "failed",
                "workflow_metrics": {
                    "total_time": (datetime.now() - start_time).total_seconds(),
                    "success": False
                }
            }
    
    def _log_workflow_step(self, workflow_id: str, step_name: str, status: str, data: Any):
        """Log a workflow step"""
        step = {
            "step_name": step_name,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        
        if workflow_id in self.active_workflows:
            self.active_workflows[workflow_id]["steps"].append(step)
    
    def _update_performance_metrics(self, workflow_id: str, success: bool, response_time: float):
        """Update performance metrics"""
        self.performance_metrics["total_requests"] += 1
        
        if success:
            self.performance_metrics["successful_requests"] += 1
        else:
            self.performance_metrics["failed_requests"] += 1
        
        # Update average response time
        total_requests = self.performance_metrics["total_requests"]
        current_avg = self.performance_metrics["average_response_time"]
        self.performance_metrics["average_response_time"] = (
            (current_avg * (total_requests - 1) + response_time) / total_requests
        )
    
    async def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get status of a specific workflow"""
        if workflow_id in self.active_workflows:
            return self.active_workflows[workflow_id]
        else:
            return {"error": "Workflow not found"}
    
    async def get_all_workflows(self) -> Dict[str, Any]:
        """Get all workflows"""
        return {
            "active_workflows": self.active_workflows,
            "workflow_history": self.workflow_history[-100:],  # Last 100 workflows
            "total_workflows": len(self.workflow_history) + len(self.active_workflows)
        }
    
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics"""
        # Get metrics from all components
        icp_analytics = await self.icp_agent.get_token_count("test")  # Placeholder
        lead_analytics = await self.lead_filtering_agent.get_lead_insights([])
        model_analytics = await self.model_manager.get_model_analytics()
        prompt_analytics = self.prompt_engineer.get_prompt_analytics()
        context_analytics = self.context_enhancer.get_enhancement_analytics()
        scoring_analytics = self.adaptive_scoring.get_scoring_analytics()
        learning_analytics = await self.performance_learning.get_learning_analytics()
        
        return {
            "orchestrator_metrics": self.performance_metrics,
            "icp_analytics": icp_analytics,
            "lead_analytics": lead_analytics,
            "model_analytics": model_analytics,
            "prompt_analytics": prompt_analytics,
            "context_analytics": context_analytics,
            "scoring_analytics": scoring_analytics,
            "learning_analytics": learning_analytics
        }
    
    async def cleanup_completed_workflows(self):
        """Clean up completed workflows"""
        current_time = datetime.now()
        workflows_to_remove = []
        
        for workflow_id, workflow in self.active_workflows.items():
            if workflow["status"] in ["completed", "failed"]:
                # Move to history
                self.workflow_history.append(workflow)
                workflows_to_remove.append(workflow_id)
        
        # Remove completed workflows
        for workflow_id in workflows_to_remove:
            del self.active_workflows[workflow_id]
        
        # Keep only recent history
        if len(self.workflow_history) > 1000:
            self.workflow_history = self.workflow_history[-1000:]
        
        logger.info(f"Cleaned up {len(workflows_to_remove)} completed workflows")
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on all components"""
        health_status = {
            "overall_status": "healthy",
            "components": {},
            "timestamp": datetime.now().isoformat()
        }
        
        # Check each component
        components = {
            "icp_agent": self.icp_agent,
            "lead_filtering_agent": self.lead_filtering_agent,
            "model_manager": self.model_manager,
            "prompt_engineer": self.prompt_engineer,
            "context_enhancer": self.context_enhancer,
            "adaptive_scoring": self.adaptive_scoring,
            "performance_learning": self.performance_learning
        }
        
        for name, component in components.items():
            try:
                # Simple health check - try to access a method
                if hasattr(component, 'get_analytics'):
                    await component.get_analytics()
                elif hasattr(component, 'get_prompt_analytics'):
                    component.get_prompt_analytics()
                
                health_status["components"][name] = "healthy"
            except Exception as e:
                health_status["components"][name] = f"unhealthy: {str(e)}"
                health_status["overall_status"] = "degraded"
        
        return health_status
    
    async def shutdown(self):
        """Gracefully shutdown the orchestrator"""
        logger.info("Shutting down AI Orchestrator")
        
        # Clean up active workflows
        await self.cleanup_completed_workflows()
        
        # Close Redis connection
        try:
            self.redis_client.close()
        except Exception as e:
            logger.error(f"Error closing Redis connection: {str(e)}")
        
        logger.info("AI Orchestrator shutdown complete")
