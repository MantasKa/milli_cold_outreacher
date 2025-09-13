"""
AI Data Models
SQLAlchemy models for AI-related data
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, JSON, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class ICPProfile(Base):
    """ICP Profile model matching actual database schema"""
    __tablename__ = "icp_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    company_size_min = Column(Integer, nullable=True)
    company_size_max = Column(Integer, nullable=True)
    locations = Column(JSON, nullable=True)
    job_titles = Column(JSON, nullable=True)
    pain_points = Column(JSON, nullable=True)
    budget_range = Column(String(50), nullable=True)
    technology_stack = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    leads = relationship("Lead", back_populates="icp_profile")
    scoring_sessions = relationship("ScoringSession", back_populates="icp_profile")

class Lead(Base):
    """Lead model with AI scoring"""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    industry = Column(String(100))
    company_size = Column(String(50))
    location = Column(String(255))
    website = Column(String(255))
    description = Column(Text)
    
    # AI scoring fields
    ai_score = Column(Float, nullable=True)
    ai_confidence = Column(Float, nullable=True)
    adaptive_score = Column(JSON, nullable=True)
    scoring_metadata = Column(JSON, nullable=True)
    
    # Engagement data
    website_visits = Column(Integer, default=0)
    email_opens = Column(Integer, default=0)
    content_downloads = Column(Integer, default=0)
    social_media_engagement = Column(Integer, default=0)
    event_attendance = Column(Integer, default=0)
    demo_requests = Column(Integer, default=0)
    pricing_page_visits = Column(Integer, default=0)
    
    # Intent signals
    intent_signals = Column(JSON, nullable=True)
    urgency_indicators = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Foreign keys
    icp_profile_id = Column(Integer, ForeignKey("icp_profiles.id"), nullable=True)
    
    # Relationships
    icp_profile = relationship("ICPProfile", back_populates="leads")
    scoring_sessions = relationship("ScoringSession", back_populates="lead")

class ScoringSession(Base):
    """Scoring session model for tracking AI scoring activities"""
    __tablename__ = "scoring_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_type = Column(String(50), nullable=False)  # 'icp_generation', 'lead_scoring', etc.
    
    # Input data
    input_data = Column(JSON, nullable=True)
    requirements = Column(JSON, nullable=True)
    
    # Results
    result_data = Column(JSON, nullable=True)
    performance_metrics = Column(JSON, nullable=True)
    
    # AI model information
    model_used = Column(String(100))
    model_confidence = Column(Float)
    validation_result = Column(JSON, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Status
    status = Column(String(20), default="running")  # 'running', 'completed', 'failed'
    error_message = Column(Text, nullable=True)
    
    # Foreign keys
    icp_profile_id = Column(Integer, ForeignKey("icp_profiles.id"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    
    # Relationships
    icp_profile = relationship("ICPProfile", back_populates="scoring_sessions")
    lead = relationship("Lead", back_populates="scoring_sessions")

class ModelPerformance(Base):
    """Model performance tracking"""
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    task_type = Column(String(50), nullable=False)
    
    # Performance metrics
    success_rate = Column(Float)
    average_response_time = Column(Float)
    total_requests = Column(Integer, default=0)
    successful_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)
    
    # Cost tracking
    total_cost = Column(Float, default=0.0)
    cost_per_request = Column(Float, default=0.0)
    
    # Quality metrics
    average_accuracy = Column(Float)
    average_confidence = Column(Float)
    
    # Timestamps
    recorded_at = Column(DateTime, default=datetime.utcnow)
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)

class LearningData(Base):
    """Learning data for performance improvement"""
    __tablename__ = "learning_data"
    
    id = Column(Integer, primary_key=True, index=True)
    task_type = Column(String(50), nullable=False)
    
    # Input and output data
    input_features = Column(JSON, nullable=True)
    predicted_output = Column(JSON, nullable=True)
    actual_output = Column(JSON, nullable=True)
    
    # Performance metrics
    accuracy = Column(Float)
    absolute_error = Column(Float)
    squared_error = Column(Float)
    relative_error = Column(Float)
    
    # Model information
    model_name = Column(String(100))
    model_version = Column(String(50))
    
    # Feedback
    feedback_data = Column(JSON, nullable=True)
    feedback_timestamp = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

class PromptTemplate(Base):
    """Prompt template storage"""
    __tablename__ = "prompt_templates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    
    # Template data
    template_content = Column(Text, nullable=False)
    strategy = Column(String(50), nullable=False)  # 'chain_of_thought', 'few_shot', etc.
    
    # Examples and metadata
    examples = Column(JSON, nullable=True)
    parameters = Column(JSON, nullable=True)
    
    # Usage tracking
    usage_count = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ContextEnhancement(Base):
    """Context enhancement tracking"""
    __tablename__ = "context_enhancements"
    
    id = Column(Integer, primary_key=True, index=True)
    enhancement_type = Column(String(50), nullable=False)  # 'company_context', 'lead_context'
    
    # Input and output data
    input_data = Column(JSON, nullable=True)
    enhanced_data = Column(JSON, nullable=True)
    
    # Enhancement metadata
    fields_added = Column(JSON, nullable=True)
    enhancement_confidence = Column(Float)
    
    # Performance metrics
    processing_time = Column(Float)
    cache_hit = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

class WorkflowExecution(Base):
    """Workflow execution tracking"""
    __tablename__ = "workflow_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(String(100), nullable=False, unique=True)
    workflow_type = Column(String(50), nullable=False)
    
    # Workflow data
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    steps = Column(JSON, nullable=True)
    
    # Performance metrics
    total_time = Column(Float)
    steps_completed = Column(Integer)
    success = Column(Boolean, default=False)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    error_details = Column(JSON, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class FeatureImportance(Base):
    """Feature importance tracking for learning"""
    __tablename__ = "feature_importance"
    
    id = Column(Integer, primary_key=True, index=True)
    task_type = Column(String(50), nullable=False)
    model_name = Column(String(100), nullable=False)
    
    # Feature importance data
    feature_names = Column(JSON, nullable=True)
    importance_scores = Column(JSON, nullable=True)
    
    # Model performance
    model_accuracy = Column(Float)
    model_r2_score = Column(Float)
    model_mse = Column(Float)
    
    # Timestamps
    recorded_at = Column(DateTime, default=datetime.utcnow)

class CostTracking(Base):
    """Cost tracking for AI operations"""
    __tablename__ = "cost_tracking"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    task_type = Column(String(50), nullable=False)
    
    # Cost data
    tokens_used = Column(Integer, default=0)
    cost_per_token = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    
    # Request data
    request_count = Column(Integer, default=1)
    success = Column(Boolean, default=True)
    
    # Timestamps
    recorded_at = Column(DateTime, default=datetime.utcnow)
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)

class LeadDiscoverySession(Base):
    """Lead discovery session tracking"""
    __tablename__ = "lead_discovery_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    icp_profile_id = Column(Integer, ForeignKey("icp_profiles.id"), nullable=True)
    search_parameters = Column(JSON, nullable=True)
    prompts_generated = Column(JSON, nullable=True)
    leads_found = Column(Integer, default=0)
    leads_validated = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    icp_profile = relationship("ICPProfile")
    discovered_leads = relationship("DiscoveredLead", back_populates="session")
    metrics = relationship("LeadDiscoveryMetric", back_populates="session")
    search_strategies = relationship("SearchStrategy", back_populates="session")

class DiscoveredLead(Base):
    """Discovered lead data"""
    __tablename__ = "discovered_leads"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("lead_discovery_sessions.id"), nullable=True)
    source = Column(String(100), nullable=True)
    raw_data = Column(JSON, nullable=True)
    processed_data = Column(JSON, nullable=True)
    validation_score = Column(Float, nullable=True)
    is_validated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("LeadDiscoverySession", back_populates="discovered_leads")

class DataSource(Base):
    """Data source configuration"""
    __tablename__ = "data_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime, nullable=True)
    configuration = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class LeadDiscoveryMetric(Base):
    """Lead discovery metrics tracking"""
    __tablename__ = "lead_discovery_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("lead_discovery_sessions.id"), nullable=True)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=True)
    metric_data = Column(JSON, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("LeadDiscoverySession", back_populates="metrics")

class SearchStrategy(Base):
    """Search strategy tracking"""
    __tablename__ = "search_strategies"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("lead_discovery_sessions.id"), nullable=True)
    strategy_name = Column(String(100), nullable=False)
    strategy_type = Column(String(50), nullable=False)
    parameters = Column(JSON, nullable=True)
    results_count = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("LeadDiscoverySession", back_populates="search_strategies")
