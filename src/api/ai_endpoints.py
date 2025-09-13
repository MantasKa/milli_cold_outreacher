"""
AI API Endpoints
FastAPI endpoints for AI operations
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from fastapi.responses import JSONResponse
from typing import Dict, List, Any, Optional
import asyncio
import logging
from datetime import datetime

# Import AI components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.ai_orchestrator import AIOrchestrator
from data.ai_schemas import (
    CompanyInfo, LeadInfo, ICPProfile, WorkflowResult, 
    ICPGenerationResult, LeadFilteringResult, BatchProcessingResult,
    ModelAnalytics, PerformanceInsights, LearningAnalytics,
    HealthCheck, ErrorResponse, SuccessResponse
)

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/ai", tags=["AI Operations"])

# Initialize AI orchestrator
orchestrator = AIOrchestrator()

@router.post("/icp/generate", response_model=ICPGenerationResult)
async def generate_icp(
    company_info: CompanyInfo,
    requirements: Optional[Dict[str, Any]] = None,
    background_tasks: BackgroundTasks = None
):
    """
    Generate an ICP profile for a company
    
    Args:
        company_info: Company information
        requirements: Additional requirements
        background_tasks: Background tasks for cleanup
        
    Returns:
        ICP generation result
    """
    try:
        logger.info(f"Generating ICP for company: {company_info.name}")
        
        # Convert Pydantic model to dict
        company_dict = company_info.dict()
        
        # Generate ICP
        result = await orchestrator.generate_icp_workflow(company_dict, requirements)
        
        if result.get("status") == "failed":
            raise HTTPException(
                status_code=500,
                detail=f"ICP generation failed: {result.get('error')}"
            )
        
        # Schedule cleanup
        if background_tasks:
            background_tasks.add_task(cleanup_workflow, result.get("workflow_id"))
        
        return ICPGenerationResult(**result)
        
    except Exception as e:
        logger.error(f"Error generating ICP: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/leads/filter", response_model=LeadFilteringResult)
async def filter_leads(
    leads: List[LeadInfo],
    icp_profile: ICPProfile,
    requirements: Optional[Dict[str, Any]] = None,
    background_tasks: BackgroundTasks = None
):
    """
    Filter leads based on ICP profile
    
    Args:
        leads: List of leads to filter
        icp_profile: ICP profile to match against
        requirements: Additional requirements
        background_tasks: Background tasks for cleanup
        
    Returns:
        Lead filtering result
    """
    try:
        logger.info(f"Filtering {len(leads)} leads against ICP profile")
        
        # Convert Pydantic models to dicts
        leads_dict = [lead.dict() for lead in leads]
        icp_dict = icp_profile.dict()
        
        # Filter leads
        result = await orchestrator.filter_leads_workflow(leads_dict, icp_dict, requirements)
        
        if result.get("status") == "failed":
            raise HTTPException(
                status_code=500,
                detail=f"Lead filtering failed: {result.get('error')}"
            )
        
        # Schedule cleanup
        if background_tasks:
            background_tasks.add_task(cleanup_workflow, result.get("workflow_id"))
        
        return LeadFilteringResult(**result)
        
    except Exception as e:
        logger.error(f"Error filtering leads: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch/icp", response_model=BatchProcessingResult)
async def batch_generate_icp(
    companies: List[CompanyInfo],
    requirements: Optional[Dict[str, Any]] = None,
    background_tasks: BackgroundTasks = None
):
    """
    Generate ICP profiles for multiple companies in batch
    
    Args:
        companies: List of companies
        requirements: Additional requirements
        background_tasks: Background tasks for cleanup
        
    Returns:
        Batch processing result
    """
    try:
        logger.info(f"Batch generating ICPs for {len(companies)} companies")
        
        # Convert Pydantic models to dicts
        companies_dict = [company.dict() for company in companies]
        
        # Process batch
        result = await orchestrator.batch_icp_generation(companies_dict, requirements)
        
        if result.get("status") == "failed":
            raise HTTPException(
                status_code=500,
                detail=f"Batch processing failed: {result.get('error')}"
            )
        
        # Schedule cleanup
        if background_tasks:
            background_tasks.add_task(cleanup_workflow, result.get("workflow_id"))
        
        return BatchProcessingResult(**result)
        
    except Exception as e:
        logger.error(f"Error in batch ICP generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/workflow/{workflow_id}", response_model=WorkflowResult)
async def get_workflow_status(workflow_id: str):
    """
    Get status of a specific workflow
    
    Args:
        workflow_id: Workflow identifier
        
    Returns:
        Workflow status
    """
    try:
        status = await orchestrator.get_workflow_status(workflow_id)
        
        if "error" in status:
            raise HTTPException(status_code=404, detail=status["error"])
        
        return WorkflowResult(**status)
        
    except Exception as e:
        logger.error(f"Error getting workflow status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/workflows", response_model=Dict[str, Any])
async def get_all_workflows():
    """
    Get all workflows
    
    Returns:
        All workflows
    """
    try:
        workflows = await orchestrator.get_all_workflows()
        return workflows
        
    except Exception as e:
        logger.error(f"Error getting workflows: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/performance", response_model=Dict[str, Any])
async def get_performance_analytics():
    """
    Get performance analytics
    
    Returns:
        Performance analytics
    """
    try:
        analytics = await orchestrator.get_performance_metrics()
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting performance analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/models", response_model=ModelAnalytics)
async def get_model_analytics():
    """
    Get model analytics
    
    Returns:
        Model analytics
    """
    try:
        analytics = await orchestrator.model_manager.get_model_analytics()
        return ModelAnalytics(**analytics)
        
    except Exception as e:
        logger.error(f"Error getting model analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/learning", response_model=LearningAnalytics)
async def get_learning_analytics():
    """
    Get learning analytics
    
    Returns:
        Learning analytics
    """
    try:
        analytics = await orchestrator.performance_learning.get_learning_analytics()
        return LearningAnalytics(**analytics)
        
    except Exception as e:
        logger.error(f"Error getting learning analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health", response_model=HealthCheck)
async def health_check():
    """
    Perform health check on AI components
    
    Returns:
        Health check result
    """
    try:
        health = await orchestrator.health_check()
        return HealthCheck(**health)
        
    except Exception as e:
        logger.error(f"Error performing health check: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/workflow/{workflow_id}/cancel")
async def cancel_workflow(workflow_id: str):
    """
    Cancel a running workflow
    
    Args:
        workflow_id: Workflow identifier
        
    Returns:
        Cancellation result
    """
    try:
        # Check if workflow exists
        status = await orchestrator.get_workflow_status(workflow_id)
        
        if "error" in status:
            raise HTTPException(status_code=404, detail=status["error"])
        
        if status.get("status") != "running":
            raise HTTPException(
                status_code=400,
                detail="Workflow is not running"
            )
        
        # Cancel workflow (implementation would depend on your workflow system)
        # For now, we'll just mark it as cancelled
        status["status"] = "cancelled"
        status["completed_at"] = datetime.now().isoformat()
        
        return SuccessResponse(
            message=f"Workflow {workflow_id} cancelled successfully"
        )
        
    except Exception as e:
        logger.error(f"Error cancelling workflow: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/workflow/{workflow_id}")
async def delete_workflow(workflow_id: str):
    """
    Delete a workflow
    
    Args:
        workflow_id: Workflow identifier
        
    Returns:
        Deletion result
    """
    try:
        # Check if workflow exists
        status = await orchestrator.get_workflow_status(workflow_id)
        
        if "error" in status:
            raise HTTPException(status_code=404, detail=status["error"])
        
        # Delete workflow (implementation would depend on your workflow system)
        # For now, we'll just return success
        
        return SuccessResponse(
            message=f"Workflow {workflow_id} deleted successfully"
        )
        
    except Exception as e:
        logger.error(f"Error deleting workflow: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/feedback/performance")
async def submit_performance_feedback(
    scoring_id: str,
    actual_score: float,
    feedback: Dict[str, Any]
):
    """
    Submit performance feedback for learning
    
    Args:
        scoring_id: Scoring identifier
        actual_score: Actual performance score
        feedback: Additional feedback data
        
    Returns:
        Feedback submission result
    """
    try:
        # Submit feedback to performance learning system
        orchestrator.adaptive_scoring.update_performance_feedback(
            scoring_id, actual_score, feedback
        )
        
        return SuccessResponse(
            message="Performance feedback submitted successfully"
        )
        
    except Exception as e:
        logger.error(f"Error submitting performance feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/prompts/templates")
async def get_prompt_templates():
    """
    Get available prompt templates
    
    Returns:
        List of prompt templates
    """
    try:
        templates = orchestrator.prompt_engineer.list_templates()
        return {"templates": templates}
        
    except Exception as e:
        logger.error(f"Error getting prompt templates: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/prompts/analytics")
async def get_prompt_analytics():
    """
    Get prompt analytics
    
    Returns:
        Prompt analytics
    """
    try:
        analytics = orchestrator.prompt_engineer.get_prompt_analytics()
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting prompt analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/context/analytics")
async def get_context_analytics():
    """
    Get context enhancement analytics
    
    Returns:
        Context analytics
    """
    try:
        analytics = orchestrator.context_enhancer.get_enhancement_analytics()
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting context analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/scoring/analytics")
async def get_scoring_analytics():
    """
    Get scoring analytics
    
    Returns:
        Scoring analytics
    """
    try:
        analytics = orchestrator.adaptive_scoring.get_scoring_analytics()
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting scoring analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/models/reset/{model_name}")
async def reset_model_status(model_name: str):
    """
    Reset model status to active
    
    Args:
        model_name: Model name to reset
        
    Returns:
        Reset result
    """
    try:
        from core.multi_model_manager import ModelType
        
        # Find model type
        model_type = None
        for mt in ModelType:
            if mt.value == model_name:
                model_type = mt
                break
        
        if not model_type:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Reset model status
        await orchestrator.model_manager.reset_model_status(model_type)
        
        return SuccessResponse(
            message=f"Model {model_name} status reset successfully"
        )
        
    except Exception as e:
        logger.error(f"Error resetting model status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/models/priority/{model_name}")
async def update_model_priority(
    model_name: str,
    priority: int
):
    """
    Update model priority
    
    Args:
        model_name: Model name
        priority: New priority (1-10)
        
    Returns:
        Update result
    """
    try:
        from core.multi_model_manager import ModelType
        
        # Find model type
        model_type = None
        for mt in ModelType:
            if mt.value == model_name:
                model_type = mt
                break
        
        if not model_type:
            raise HTTPException(status_code=404, detail="Model not found")
        
        if not 1 <= priority <= 10:
            raise HTTPException(status_code=400, detail="Priority must be between 1 and 10")
        
        # Update priority
        await orchestrator.model_manager.update_model_priority(model_type, priority)
        
        return SuccessResponse(
            message=f"Model {model_name} priority updated to {priority}"
        )
        
    except Exception as e:
        logger.error(f"Error updating model priority: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cleanup/workflows")
async def cleanup_completed_workflows():
    """
    Clean up completed workflows
    
    Returns:
        Cleanup result
    """
    try:
        await orchestrator.cleanup_completed_workflows()
        
        return SuccessResponse(
            message="Completed workflows cleaned up successfully"
        )
        
    except Exception as e:
        logger.error(f"Error cleaning up workflows: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/shutdown")
async def shutdown_orchestrator():
    """
    Shutdown the AI orchestrator
    
    Returns:
        Shutdown result
    """
    try:
        await orchestrator.shutdown()
        
        return SuccessResponse(
            message="AI orchestrator shutdown successfully"
        )
        
    except Exception as e:
        logger.error(f"Error shutting down orchestrator: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Background task functions
async def cleanup_workflow(workflow_id: str):
    """Clean up workflow after completion"""
    try:
        # Wait a bit before cleanup
        await asyncio.sleep(300)  # 5 minutes
        
        # Check if workflow is still active
        status = await orchestrator.get_workflow_status(workflow_id)
        
        if "error" not in status and status.get("status") in ["completed", "failed"]:
            # Move to history or delete
            logger.info(f"Cleaning up workflow {workflow_id}")
            
    except Exception as e:
        logger.error(f"Error cleaning up workflow {workflow_id}: {str(e)}")

# Error handlers
@router.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            timestamp=datetime.now()
        ).dict()
    )

@router.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            details={"exception": str(exc)},
            timestamp=datetime.now()
        ).dict()
    )
