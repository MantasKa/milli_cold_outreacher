"""
AI Pydantic Schemas
Data validation schemas for AI operations
"""
from pydantic import BaseModel, Field, validator, ConfigDict
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from enum import Enum

class ModelType(str, Enum):
    """Available model types"""
    GPT5 = "gpt-5"
    GPT4 = "gpt-4"
    GPT35 = "gpt-3.5-turbo"
    CLAUDE_3_SONNET = "claude-3-sonnet-20240229"
    CLAUDE_3_HAIKU = "claude-3-haiku-20240307"
    CLAUDE_3_OPUS = "claude-3-opus-20240229"

class TaskType(str, Enum):
    """Available task types"""
    ICP_GENERATION = "icp_generation"
    LEAD_FILTERING = "lead_filtering"
    ENGAGEMENT_SCORING = "engagement_scoring"
    INTENT_SCORING = "intent_scoring"
    LEAD_DISCOVERY = "lead_discovery"
    LEAD_VALIDATION = "lead_validation"

class WorkflowStatus(str, Enum):
    """Workflow status values"""
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class CompanyInfo(BaseModel):
    """Company information schema"""
    name: str = Field(..., min_length=1, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    size: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    
    @validator('website')
    def validate_website(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            return f"https://{v}"
        return v

class TargetDemographics(BaseModel):
    """Target demographics schema"""
    company_size: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=255)
    technology_adoption: Optional[str] = Field(None, max_length=100)

class Psychographics(BaseModel):
    """Psychographics schema"""
    company_culture: Optional[str] = Field(None, max_length=500)
    values: Optional[List[str]] = Field(None, max_items=10)
    decision_making_style: Optional[str] = Field(None, max_length=200)
    risk_tolerance: Optional[str] = Field(None, max_length=100)
    innovation_appetite: Optional[str] = Field(None, max_length=100)

class BehavioralPatterns(BaseModel):
    """Behavioral patterns schema"""
    buying_behavior: Optional[str] = Field(None, max_length=500)
    research_process: Optional[str] = Field(None, max_length=500)
    evaluation_criteria: Optional[List[str]] = Field(None, max_items=10)
    vendor_selection: Optional[str] = Field(None, max_length=500)

class SuccessMetrics(BaseModel):
    """Success metrics schema"""
    primary_goals: Optional[List[str]] = Field(None, max_items=10)
    kpis: Optional[List[str]] = Field(None, max_items=10)
    roi_expectations: Optional[str] = Field(None, max_length=200)
    timeline: Optional[str] = Field(None, max_length=200)

class IdealTiming(BaseModel):
    """Ideal timing schema"""
    buying_seasons: Optional[List[str]] = Field(None, max_items=10)
    budget_cycles: Optional[str] = Field(None, max_length=200)
    trigger_events: Optional[List[str]] = Field(None, max_items=10)

class BudgetRange(BaseModel):
    """Budget range schema"""
    min_budget: Optional[float] = Field(None, ge=0)
    max_budget: Optional[float] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=10)
    approval_process: Optional[str] = Field(None, max_length=500)
    
    @validator('max_budget')
    def validate_budget_range(cls, v, values):
        if v and 'min_budget' in values and values['min_budget']:
            if v < values['min_budget']:
                raise ValueError('max_budget must be greater than min_budget')
        return v

class DecisionMakers(BaseModel):
    """Decision makers schema"""
    primary_roles: Optional[List[str]] = Field(None, max_items=10)
    influence_hierarchy: Optional[List[str]] = Field(None, max_items=10)
    stakeholder_priorities: Optional[List[str]] = Field(None, max_items=10)

class ICPProfile(BaseModel):
    """ICP Profile schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    target_demographics: Optional[TargetDemographics] = None
    psychographics: Optional[Psychographics] = None
    behavioral_patterns: Optional[BehavioralPatterns] = None
    pain_points: Optional[List[str]] = Field(None, max_items=20)
    success_metrics: Optional[SuccessMetrics] = None
    ideal_timing: Optional[IdealTiming] = None
    budget_range: Optional[BudgetRange] = None
    decision_makers: Optional[DecisionMakers] = None
    
    # AI metadata
    confidence_score: Optional[float] = Field(None, ge=0, le=1)
    reasoning: Optional[str] = Field(None, max_length=1000)
    
    # Generation metadata
    generated_at: Optional[datetime] = None
    model_used: Optional[str] = None
    ai_generated: Optional[bool] = False

class LeadInfo(BaseModel):
    """Lead information schema"""
    company_name: str = Field(..., min_length=1, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    company_size: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    
    # Engagement data
    website_visits: Optional[int] = Field(None, ge=0)
    email_opens: Optional[int] = Field(None, ge=0)
    content_downloads: Optional[int] = Field(None, ge=0)
    social_media_engagement: Optional[int] = Field(None, ge=0)
    event_attendance: Optional[int] = Field(None, ge=0)
    demo_requests: Optional[int] = Field(None, ge=0)
    pricing_page_visits: Optional[int] = Field(None, ge=0)
    
    # Intent signals
    intent_signals: Optional[Dict[str, Any]] = None
    urgency_indicators: Optional[Dict[str, Any]] = None
    
    @validator('website')
    def validate_website(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            return f"https://{v}"
        return v

class ScoringResult(BaseModel):
    """Scoring result schema"""
    score: float = Field(..., ge=0, le=1)
    confidence: float = Field(..., ge=0, le=1)
    reasoning: str = Field(..., max_length=1000)
    features_used: List[str] = Field(..., max_items=50)
    base_score: Optional[float] = Field(None, ge=0, le=1)
    adaptive_adjustments: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class ValidationResult(BaseModel):
    """Validation result schema"""
    is_valid: bool
    confidence: float = Field(..., ge=0, le=1)
    issues: List[str] = Field(default_factory=list, max_items=20)
    suggestions: List[str] = Field(default_factory=list, max_items=20)

class WorkflowStep(BaseModel):
    """Workflow step schema"""
    step_name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    timestamp: datetime = Field(default_factory=datetime.now)
    data: Optional[Dict[str, Any]] = None

class WorkflowMetrics(BaseModel):
    """Workflow metrics schema"""
    total_time: float = Field(..., ge=0)
    steps_completed: int = Field(..., ge=0)
    success: bool
    leads_processed: Optional[int] = Field(None, ge=0)
    leads_filtered: Optional[int] = Field(None, ge=0)
    filter_rate: Optional[float] = Field(None, ge=0, le=1)

class WorkflowResult(BaseModel):
    """Workflow result schema"""
    workflow_id: str = Field(..., max_length=100)
    status: WorkflowStatus
    result_data: Optional[Dict[str, Any]] = None
    workflow_metrics: WorkflowMetrics
    error_message: Optional[str] = None
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

class ICPGenerationResult(WorkflowResult):
    """ICP generation result schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    icp_profile: ICPProfile
    quality_score: Optional[ScoringResult] = None
    validation_result: Optional[ValidationResult] = None
    enhanced_context: Optional[Dict[str, Any]] = None
    model_used: Optional[str] = None

class LeadFilteringResult(WorkflowResult):
    """Lead filtering result schema"""
    filtered_leads: List[Dict[str, Any]] = Field(..., max_items=10000)
    insights: Optional[Dict[str, Any]] = None
    enhanced_icp: Optional[Dict[str, Any]] = None

class BatchProcessingResult(WorkflowResult):
    """Batch processing result schema"""
    successful_results: List[Dict[str, Any]] = Field(default_factory=list)
    failed_results: List[Dict[str, Any]] = Field(default_factory=list)
    exceptions: List[str] = Field(default_factory=list)
    success_rate: float = Field(..., ge=0, le=1)

class ModelAnalytics(BaseModel):
    """Model analytics schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    total_requests: int = Field(..., ge=0)
    success_rate: float = Field(..., ge=0, le=1)
    average_response_time: float = Field(..., ge=0)
    model_usage: Dict[str, int] = Field(default_factory=dict)
    cost_analysis: Dict[str, float] = Field(default_factory=dict)
    performance_by_model: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

class PerformanceInsights(BaseModel):
    """Performance insights schema"""
    total_records: int = Field(..., ge=0)
    average_accuracy: float = Field(..., ge=0, le=1)
    average_absolute_error: float = Field(..., ge=0)
    average_relative_error: float = Field(..., ge=0)
    performance_trend: str = Field(..., max_length=20)
    feature_importance: Dict[str, List[float]] = Field(default_factory=dict)
    learning_events: int = Field(..., ge=0)
    last_learning: Optional[datetime] = None

class LearningAnalytics(BaseModel):
    """Learning analytics schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    total_performance_records: int = Field(..., ge=0)
    total_learning_events: int = Field(..., ge=0)
    task_types: List[str] = Field(default_factory=list)
    performance_by_task: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    learning_trends: Dict[str, List[Dict[str, Any]]] = Field(default_factory=dict)
    feature_importance: Dict[str, List[float]] = Field(default_factory=dict)
    model_performance: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

class PromptTemplate(BaseModel):
    """Prompt template schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    template_content: str = Field(..., min_length=1)
    strategy: str = Field(..., max_length=50)
    examples: Optional[List[Dict[str, Any]]] = Field(None, max_items=20)
    parameters: Optional[Dict[str, Any]] = None
    usage_count: int = Field(default=0, ge=0)
    success_rate: float = Field(default=0.0, ge=0, le=1)

class ContextEnhancement(BaseModel):
    """Context enhancement schema"""
    enhancement_type: str = Field(..., max_length=50)
    input_data: Dict[str, Any]
    enhanced_data: Dict[str, Any]
    fields_added: List[str] = Field(default_factory=list)
    enhancement_confidence: float = Field(..., ge=0, le=1)
    processing_time: float = Field(..., ge=0)
    cache_hit: bool = False

class FeatureImportance(BaseModel):
    """Feature importance schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    task_type: str = Field(..., max_length=50)
    model_name: str = Field(..., max_length=100)
    feature_names: List[str] = Field(..., max_items=100)
    importance_scores: List[float] = Field(..., max_items=100)
    model_accuracy: float = Field(..., ge=0, le=1)
    model_r2_score: float = Field(..., ge=-1, le=1)
    model_mse: float = Field(..., ge=0)
    recorded_at: datetime = Field(default_factory=datetime.now)

class CostTracking(BaseModel):
    """Cost tracking schema"""
    model_config = ConfigDict(protected_namespaces=())
    
    model_name: str = Field(..., max_length=100)
    task_type: str = Field(..., max_length=50)
    tokens_used: int = Field(..., ge=0)
    cost_per_token: float = Field(..., ge=0)
    total_cost: float = Field(..., ge=0)
    request_count: int = Field(default=1, ge=1)
    success: bool = True
    recorded_at: datetime = Field(default_factory=datetime.now)

class HealthCheck(BaseModel):
    """Health check schema"""
    overall_status: str = Field(..., max_length=20)
    components: Dict[str, str] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)

class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str = Field(..., max_length=500)
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class SuccessResponse(BaseModel):
    """Success response schema"""
    message: str = Field(..., max_length=500)
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# Lead Discovery Schemas

class LeadSearchParameters(BaseModel):
    """Lead search parameters schema"""
    max_leads: int = Field(default=100, ge=1, le=1000)
    search_depth: str = Field(default="medium", pattern="^(shallow|medium|deep)$")
    sources: List[str] = Field(default=["web", "social"], max_items=10)
    validation_threshold: float = Field(default=0.7, ge=0, le=1)
    industry_focus: Optional[str] = Field(None, max_length=100)
    location_focus: Optional[str] = Field(None, max_length=255)
    company_size_focus: Optional[str] = Field(None, max_length=50)
    technology_focus: Optional[List[str]] = Field(None, max_items=10)
    pain_point_focus: Optional[List[str]] = Field(None, max_items=10)

class LeadDiscoveryResult(WorkflowResult):
    """Lead discovery result schema"""
    discovered_leads: List[Dict[str, Any]] = Field(..., max_items=10000)
    search_strategies: List[Dict[str, Any]] = Field(default_factory=list)
    sources_used: List[str] = Field(default_factory=list)
    total_leads_found: int = Field(..., ge=0)
    high_quality_leads: int = Field(..., ge=0)
    validation_metrics: Optional[Dict[str, Any]] = None
    discovery_time: Optional[float] = Field(None, ge=0)
    quality_distribution: Optional[Dict[str, int]] = None

class LeadValidationResult(WorkflowResult):
    """Lead validation result schema"""
    validated_leads: List[Dict[str, Any]] = Field(..., max_items=10000)
    validation_metrics: Dict[str, Any] = Field(default_factory=dict)
    quality_distribution: Dict[str, int] = Field(default_factory=dict)
    validation_issues: List[str] = Field(default_factory=list)
    validation_suggestions: List[str] = Field(default_factory=list)
    average_validation_score: Optional[float] = Field(None, ge=0, le=1)

class DiscoverySession(BaseModel):
    """Discovery session schema"""
    session_id: str = Field(..., max_length=100)
    icp_profile_id: int = Field(..., ge=1)
    search_parameters: LeadSearchParameters
    status: str = Field(..., max_length=20)
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    leads_discovered: int = Field(default=0, ge=0)
    leads_validated: int = Field(default=0, ge=0)
    prompts_generated: Optional[Dict[str, List[str]]] = None
    search_strategies: Optional[List[Dict[str, Any]]] = None
    metrics: Optional[Dict[str, Any]] = None

class DiscoveredLead(BaseModel):
    """Discovered lead schema"""
    company_name: str = Field(..., min_length=1, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    company_size: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    source: str = Field(..., max_length=100)
    search_query: Optional[str] = Field(None, max_length=500)
    validation_score: Optional[float] = Field(None, ge=0, le=1)
    is_validated: bool = Field(default=False)
    contact_info: Optional[Dict[str, Any]] = None
    social_links: Optional[Dict[str, str]] = None
    industry_keywords: Optional[List[str]] = None
    discovered_at: datetime = Field(default_factory=datetime.now)
    validation_timestamp: Optional[datetime] = None
    validation_metadata: Optional[Dict[str, Any]] = None

class SearchStrategy(BaseModel):
    """Search strategy schema"""
    name: str = Field(..., max_length=100)
    strategy_type: str = Field(..., max_length=50)
    queries: List[str] = Field(..., max_items=50)
    expected_results: Optional[int] = Field(None, ge=0)
    success_criteria: Optional[str] = Field(None, max_length=500)
    parameters: Optional[Dict[str, Any]] = None
    results_count: int = Field(default=0, ge=0)
    success_rate: float = Field(default=0.0, ge=0, le=1)

class DataSource(BaseModel):
    """Data source schema"""
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    is_active: bool = Field(default=True)
    last_used: Optional[datetime] = None
    configuration: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.now)

class LeadDiscoveryMetrics(BaseModel):
    """Lead discovery metrics schema"""
    session_id: int = Field(..., ge=1)
    metric_name: str = Field(..., max_length=100)
    metric_value: Optional[float] = Field(None)
    metric_data: Optional[Dict[str, Any]] = None
    recorded_at: datetime = Field(default_factory=datetime.now)

class WebSearchResult(BaseModel):
    """Web search result schema"""
    title: str = Field(..., max_length=500)
    url: str = Field(..., max_length=1000)
    snippet: Optional[str] = Field(None, max_length=2000)
    domain: Optional[str] = Field(None, max_length=255)
    source: str = Field(..., max_length=50)
    scraped_at: datetime = Field(default_factory=datetime.now)
    relevance_score: Optional[float] = Field(None, ge=0, le=1)

class SocialMediaProfile(BaseModel):
    """Social media profile schema"""
    platform: str = Field(..., max_length=50)
    company_name: str = Field(..., max_length=255)
    profile_url: Optional[str] = Field(None, max_length=1000)
    bio: Optional[str] = Field(None, max_length=2000)
    followers: Optional[int] = Field(None, ge=0)
    following: Optional[int] = Field(None, ge=0)
    location: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=1000)
    recent_posts: Optional[List[Dict[str, Any]]] = None
    scraped_at: datetime = Field(default_factory=datetime.now)

class LeadEnrichmentData(BaseModel):
    """Lead enrichment data schema"""
    company_name: str = Field(..., max_length=255)
    enriched_data: Dict[str, Any]
    enrichment_source: str = Field(..., max_length=100)
    enrichment_timestamp: datetime = Field(default_factory=datetime.now)
    confidence_score: Optional[float] = Field(None, ge=0, le=1)
    quality_indicators: Optional[Dict[str, bool]] = None
