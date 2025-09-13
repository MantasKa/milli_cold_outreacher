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
    HealthCheck, ErrorResponse, SuccessResponse,
    LeadSearchParameters, LeadDiscoveryResult, LeadValidationResult,
    DiscoverySession, DiscoveredLead, SearchStrategy, DataSource,
    LeadDiscoveryMetrics, WebSearchResult, SocialMediaProfile,
    LeadEnrichmentData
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

# Error handlers are moved to the main FastAPI app

# Lead Discovery Endpoints

@router.post("/leads/discover", response_model=LeadDiscoveryResult)
async def discover_leads(
    icp_profile: ICPProfile,
    search_parameters: LeadSearchParameters,
    background_tasks: BackgroundTasks = None
):
    """
    Discover leads using ICP profile
    
    Args:
        icp_profile: ICP profile for lead discovery
        search_parameters: Search configuration
        background_tasks: Background tasks for cleanup
        
    Returns:
        Lead discovery result
    """
    try:
        logger.info("Starting lead discovery process")
        
        # Generate workflow ID
        workflow_id = f"lead_discovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Start discovery workflow
        result = await orchestrator.discover_leads_workflow(
            icp_profile.dict(),
            search_parameters.dict()
        )
        
        # Create discovery result
        discovery_result = LeadDiscoveryResult(
            workflow_id=workflow_id,
            status="completed",
            result_data=result,
            workflow_metrics={
                "total_time": result.get("discovery_time", 0),
                "steps_completed": 4,
                "success": True,
                "leads_processed": result.get("total_leads_found", 0),
                "leads_filtered": result.get("validated_leads", 0),
                "filter_rate": result.get("validated_leads", 0) / max(result.get("total_leads_found", 1), 1)
            },
            discovered_leads=result.get("discovered_leads", []),
            search_strategies=result.get("search_strategies", []),
            sources_used=result.get("sources_used", []),
            total_leads_found=result.get("total_leads_found", 0),
            high_quality_leads=result.get("validated_leads", 0),
            validation_metrics=result.get("metrics", {}),
            discovery_time=result.get("discovery_time", 0),
            quality_distribution=result.get("quality_distribution", {})
        )
        
        logger.info(f"Lead discovery completed: {discovery_result.total_leads_found} leads found")
        return discovery_result
        
    except Exception as e:
        logger.error(f"Error in lead discovery: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Lead discovery failed: {str(e)}"
        )

@router.post("/leads/validate", response_model=LeadValidationResult)
async def validate_leads(
    leads: List[DiscoveredLead],
    icp_profile: ICPProfile,
    background_tasks: BackgroundTasks = None
):
    """
    Validate discovered leads against ICP criteria
    
    Args:
        leads: List of discovered leads
        icp_profile: ICP profile for validation
        background_tasks: Background tasks for cleanup
        
    Returns:
        Lead validation result
    """
    try:
        logger.info(f"Starting lead validation for {len(leads)} leads")
        
        # Generate workflow ID
        workflow_id = f"lead_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Start validation workflow
        result = await orchestrator.validate_leads_workflow(
            [lead.dict() for lead in leads],
            icp_profile.dict()
        )
        
        # Create validation result
        validation_result = LeadValidationResult(
            workflow_id=workflow_id,
            status="completed",
            result_data=result,
            workflow_metrics={
                "total_time": result.get("validation_time", 0),
                "steps_completed": 3,
                "success": True,
                "leads_processed": len(leads),
                "leads_filtered": result.get("validated_leads", 0),
                "filter_rate": result.get("validated_leads", 0) / max(len(leads), 1)
            },
            validated_leads=result.get("validated_leads", []),
            validation_metrics=result.get("validation_metrics", {}),
            quality_distribution=result.get("quality_distribution", {}),
            validation_issues=result.get("validation_issues", []),
            validation_suggestions=result.get("validation_suggestions", []),
            average_validation_score=result.get("average_validation_score", 0)
        )
        
        logger.info(f"Lead validation completed: {validation_result.workflow_metrics['leads_filtered']} leads validated")
        return validation_result
        
    except Exception as e:
        logger.error(f"Error in lead validation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Lead validation failed: {str(e)}"
        )

@router.get("/leads/sessions", response_model=List[DiscoverySession])
async def get_discovery_sessions(
    limit: int = 50,
    offset: int = 0
):
    """
    Get discovery session history
    
    Args:
        limit: Maximum number of sessions to return
        offset: Number of sessions to skip
        
    Returns:
        List of discovery sessions
    """
    try:
        logger.info(f"Fetching discovery sessions: limit={limit}, offset={offset}")
        
        # Get sessions from orchestrator
        sessions = await orchestrator.get_discovery_sessions(limit, offset)
        
        # Convert to DiscoverySession objects
        discovery_sessions = []
        for session in sessions:
            discovery_session = DiscoverySession(
                session_id=str(session.get("id", "")),
                icp_profile_id=session.get("icp_profile_id", 0),
                search_parameters=LeadSearchParameters(**session.get("search_parameters", {})),
                status=session.get("status", "unknown"),
                created_at=session.get("created_at", datetime.now()),
                completed_at=session.get("completed_at"),
                leads_discovered=session.get("leads_found", 0),
                leads_validated=session.get("leads_validated", 0),
                prompts_generated=session.get("prompts_generated"),
                search_strategies=session.get("search_strategies"),
                metrics=session.get("metrics")
            )
            discovery_sessions.append(discovery_session)
        
        logger.info(f"Retrieved {len(discovery_sessions)} discovery sessions")
        return discovery_sessions
        
    except Exception as e:
        logger.error(f"Error fetching discovery sessions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch discovery sessions: {str(e)}"
        )

# ICP Management Endpoints

@router.get("/icp/profiles", response_model=List[Dict[str, Any]])
async def get_icp_profiles():
    """
    Get all ICP profiles
    
    Returns:
        List of ICP profiles
    """
    try:
        logger.info("Fetching all ICP profiles")
        
        # Get database session
        from data.database import get_database_session
        from data.ai_models import ICPProfile
        
        session = get_database_session()
        try:
            # Query all ICP profiles
            icp_profiles = session.query(ICPProfile).all()
            
            # Convert to dictionaries
            profiles = []
            for profile in icp_profiles:
                profile_dict = {
                    "id": profile.id,
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "industry": profile.industry,
                    "company_size_min": profile.company_size_min,
                    "company_size_max": profile.company_size_max,
                    "locations": profile.locations,
                    "job_titles": profile.job_titles,
                    "pain_points": profile.pain_points,
                    "budget_range": profile.budget_range,
                    "technology_stack": profile.technology_stack,
                    "created_at": profile.created_at.isoformat() if profile.created_at else None,
                    "updated_at": profile.updated_at.isoformat() if profile.updated_at else None
                }
                profiles.append(profile_dict)
            
            logger.info(f"Retrieved {len(profiles)} ICP profiles")
            return profiles
            
        finally:
            session.close()
            
    except Exception as e:
        logger.error(f"Error fetching ICP profiles: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch ICP profiles: {str(e)}"
        )

@router.post("/icp/{icp_id}/generate-leads", response_model=LeadDiscoveryResult)
async def generate_leads_from_icp(
    icp_id: int,
    search_parameters: LeadSearchParameters,
    background_tasks: BackgroundTasks = None
):
    """
    Generate leads from a specific ICP profile
    
    Args:
        icp_id: ID of the ICP profile
        search_parameters: Search configuration
        background_tasks: Background tasks for cleanup
        
    Returns:
        Lead discovery result
    """
    try:
        logger.info(f"Generating leads from ICP profile {icp_id}")
        
        # Get database session
        from data.database import get_database_session
        from data.ai_models import ICPProfile
        
        session = get_database_session()
        try:
            # Get ICP profile
            icp_profile = session.query(ICPProfile).filter(ICPProfile.id == icp_id).first()
            if not icp_profile:
                raise HTTPException(
                    status_code=404,
                    detail=f"ICP profile with ID {icp_id} not found"
                )
            
            # Convert to ICPProfile schema using actual database fields
            icp_data = {
                "name": icp_profile.name,
                "industry": icp_profile.industry,
                "company_size_min": icp_profile.company_size_min,
                "company_size_max": icp_profile.company_size_max,
                "locations": icp_profile.locations,
                "job_titles": icp_profile.job_titles,
                "pain_points": icp_profile.pain_points,
                "budget_range": icp_profile.budget_range,
                "technology_stack": icp_profile.technology_stack,
                "created_at": icp_profile.created_at.isoformat() if icp_profile.created_at else None,
                "updated_at": icp_profile.updated_at.isoformat() if icp_profile.updated_at else None
            }
            
            # Generate workflow ID
            workflow_id = f"icp_leads_{icp_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Start discovery workflow
            result = await orchestrator.discover_leads_workflow(
                icp_data,
                search_parameters.dict()
            )
            
            # Create discovery result
            discovery_result = LeadDiscoveryResult(
                workflow_id=workflow_id,
                status="completed",
                result_data=result,
                workflow_metrics={
                    "total_time": result.get("discovery_time", 0),
                    "steps_completed": 4,
                    "success": True,
                    "leads_processed": result.get("total_leads_found", 0),
                    "leads_filtered": result.get("validated_leads", 0),
                    "filter_rate": result.get("validated_leads", 0) / max(result.get("total_leads_found", 1), 1)
                },
                discovered_leads=result.get("discovered_leads", []),
                search_strategies=result.get("search_strategies", []),
                sources_used=result.get("sources_used", []),
                total_leads_found=result.get("total_leads_found", 0),
                high_quality_leads=result.get("validated_leads", 0),
                validation_metrics=result.get("metrics", {}),
                discovery_time=result.get("discovery_time", 0),
                quality_distribution=result.get("quality_distribution", {})
            )
            
            logger.info(f"Lead generation completed for ICP {icp_id}: {discovery_result.total_leads_found} leads found")
            return discovery_result
            
        finally:
            session.close()
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating leads from ICP {icp_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate leads from ICP: {str(e)}"
        )

@router.get("/leads/sessions/{session_id}", response_model=DiscoverySession)
async def get_discovery_session(session_id: str):
    """
    Get specific discovery session details
    
    Args:
        session_id: Session ID
        
    Returns:
        Discovery session details
    """
    try:
        logger.info(f"Fetching discovery session: {session_id}")
        
        # Get session from orchestrator
        session = await orchestrator.get_discovery_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail=f"Discovery session {session_id} not found"
            )
        
        # Convert to DiscoverySession object
        discovery_session = DiscoverySession(
            session_id=str(session.get("id", "")),
            icp_profile_id=session.get("icp_profile_id", 0),
            search_parameters=LeadSearchParameters(**session.get("search_parameters", {})),
            status=session.get("status", "unknown"),
            created_at=session.get("created_at", datetime.now()),
            completed_at=session.get("completed_at"),
            leads_discovered=session.get("leads_found", 0),
            leads_validated=session.get("leads_validated", 0),
            prompts_generated=session.get("prompts_generated"),
            search_strategies=session.get("search_strategies"),
            metrics=session.get("metrics")
        )
        
        logger.info(f"Retrieved discovery session: {session_id}")
        return discovery_session
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching discovery session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch discovery session: {str(e)}"
        )

@router.get("/leads/sessions/{session_id}/leads", response_model=List[DiscoveredLead])
async def get_discovery_session_leads(session_id: str):
    """
    Get leads from a specific discovery session
    
    Args:
        session_id: Session ID
        
    Returns:
        List of discovered leads
    """
    try:
        logger.info(f"Fetching leads for session: {session_id}")
        
        # Get leads from orchestrator
        leads = await orchestrator.get_discovery_session_leads(session_id)
        
        # Convert to DiscoveredLead objects
        discovered_leads = []
        for lead in leads:
            discovered_lead = DiscoveredLead(
                company_name=lead.get("company_name", ""),
                industry=lead.get("industry"),
                company_size=lead.get("company_size"),
                location=lead.get("location"),
                website=lead.get("website"),
                description=lead.get("description"),
                source=lead.get("source", "unknown"),
                search_query=lead.get("search_query"),
                validation_score=lead.get("validation_score"),
                is_validated=lead.get("is_validated", False),
                contact_info=lead.get("contact_info"),
                social_links=lead.get("social_links"),
                industry_keywords=lead.get("industry_keywords"),
                discovered_at=lead.get("discovered_at", datetime.now()),
                validation_timestamp=lead.get("validation_timestamp"),
                validation_metadata=lead.get("validation_metadata")
            )
            discovered_leads.append(discovered_lead)
        
        logger.info(f"Retrieved {len(discovered_leads)} leads for session: {session_id}")
        return discovered_leads
        
    except Exception as e:
        logger.error(f"Error fetching session leads: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch session leads: {str(e)}"
        )

@router.get("/leads/sessions/{session_id}/metrics", response_model=List[LeadDiscoveryMetrics])
async def get_discovery_session_metrics(session_id: str):
    """
    Get metrics for a specific discovery session
    
    Args:
        session_id: Session ID
        
    Returns:
        List of discovery metrics
    """
    try:
        logger.info(f"Fetching metrics for session: {session_id}")
        
        # Get metrics from orchestrator
        metrics = await orchestrator.get_discovery_session_metrics(session_id)
        
        # Convert to LeadDiscoveryMetrics objects
        discovery_metrics = []
        for metric in metrics:
            discovery_metric = LeadDiscoveryMetrics(
                session_id=metric.get("session_id", 0),
                metric_name=metric.get("metric_name", ""),
                metric_value=metric.get("metric_value"),
                metric_data=metric.get("metric_data"),
                recorded_at=metric.get("recorded_at", datetime.now())
            )
            discovery_metrics.append(discovery_metric)
        
        logger.info(f"Retrieved {len(discovery_metrics)} metrics for session: {session_id}")
        return discovery_metrics
        
    except Exception as e:
        logger.error(f"Error fetching session metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch session metrics: {str(e)}"
        )

@router.get("/leads/data-sources", response_model=List[DataSource])
async def get_data_sources():
    """
    Get available data sources
    
    Returns:
        List of data sources
    """
    try:
        logger.info("Fetching data sources")
        
        # Get data sources from orchestrator
        sources = await orchestrator.get_data_sources()
        
        # Convert to DataSource objects
        data_sources = []
        for source in sources:
            data_source = DataSource(
                name=source.get("name", ""),
                type=source.get("type", ""),
                is_active=source.get("is_active", True),
                last_used=source.get("last_used"),
                configuration=source.get("configuration"),
                created_at=source.get("created_at", datetime.now())
            )
            data_sources.append(data_source)
        
        logger.info(f"Retrieved {len(data_sources)} data sources")
        return data_sources
        
    except Exception as e:
        logger.error(f"Error fetching data sources: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch data sources: {str(e)}"
        )

@router.post("/leads/data-sources", response_model=SuccessResponse)
async def create_data_source(
    data_source: DataSource,
    background_tasks: BackgroundTasks = None
):
    """
    Create a new data source
    
    Args:
        data_source: Data source configuration
        background_tasks: Background tasks for cleanup
        
    Returns:
        Success response
    """
    try:
        logger.info(f"Creating data source: {data_source.name}")
        
        # Create data source via orchestrator
        result = await orchestrator.create_data_source(data_source.dict())
        
        logger.info(f"Created data source: {data_source.name}")
        return SuccessResponse(
            message=f"Data source '{data_source.name}' created successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"Error creating data source: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create data source: {str(e)}"
        )

