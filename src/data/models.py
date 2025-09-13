"""Data models for the AI Outreach Engine."""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field

Base = declarative_base()


class User(Base):
    """User model for authentication and user management."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    icp_profiles = relationship("ICPProfile", back_populates="user")
    campaigns = relationship("Campaign", back_populates="user")
    leads = relationship("Lead", back_populates="user")


class ICPProfile(Base):
    """Ideal Customer Profile model."""
    __tablename__ = "icp_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    company_size_min = Column(Integer, nullable=True)
    company_size_max = Column(Integer, nullable=True)
    locations = Column(JSON, nullable=True)  # List of countries/regions
    job_titles = Column(JSON, nullable=True)  # List of target job titles
    pain_points = Column(JSON, nullable=True)  # List of identified pain points
    budget_range = Column(String(50), nullable=True)
    technology_stack = Column(JSON, nullable=True)  # List of technologies
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="icp_profiles")
    leads = relationship("Lead", back_populates="icp_profile")


class Lead(Base):
    """Lead model for storing prospect information."""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    icp_profile_id = Column(Integer, ForeignKey("icp_profiles.id"), nullable=True)
    
    # Basic Information
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(50), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    
    # Company Information
    company_name = Column(String(255), nullable=True, index=True)
    company_domain = Column(String(255), nullable=True)
    company_size = Column(Integer, nullable=True)
    industry = Column(String(100), nullable=True)
    location = Column(String(255), nullable=True)
    job_title = Column(String(255), nullable=True)
    
    # Lead Scoring
    icp_score = Column(Float, default=0.0)  # Match score with ICP
    engagement_score = Column(Float, default=0.0)  # Based on interactions
    lead_score = Column(Float, default=0.0)  # Overall lead score
    
    # Status and Tracking
    status = Column(String(50), default="new")  # new, contacted, responded, booked, unqualified
    source = Column(String(100), nullable=True)  # apollo, clearbit, csv_import, etc.
    last_contacted = Column(DateTime, nullable=True)
    response_received = Column(DateTime, nullable=True)
    meeting_booked = Column(DateTime, nullable=True)
    
    # Additional Data
    additional_data = Column(JSON, nullable=True)  # Store enriched data
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="leads")
    icp_profile = relationship("ICPProfile", back_populates="leads")
    campaign_leads = relationship("CampaignLead", back_populates="lead")
    messages = relationship("Message", back_populates="lead")


class Campaign(Base):
    """Campaign model for managing outreach campaigns."""
    __tablename__ = "campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    icp_profile_id = Column(Integer, ForeignKey("icp_profiles.id"), nullable=True)
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="draft")  # draft, active, paused, completed
    
    # Campaign Settings
    email_template = Column(Text, nullable=True)
    subject_line = Column(String(255), nullable=True)
    follow_up_sequence = Column(JSON, nullable=True)  # List of follow-up messages
    send_time_optimization = Column(Boolean, default=True)
    max_daily_sends = Column(Integer, default=50)
    
    # Performance Metrics
    total_leads = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    responses_received = Column(Integer, default=0)
    meetings_booked = Column(Integer, default=0)
    response_rate = Column(Float, default=0.0)
    booking_rate = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="campaigns")
    icp_profile = relationship("ICPProfile")
    campaign_leads = relationship("CampaignLead", back_populates="campaign")


class CampaignLead(Base):
    """Junction table for campaign-lead relationships."""
    __tablename__ = "campaign_leads"
    
    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    
    status = Column(String(50), default="pending")  # pending, sent, responded, booked, unqualified
    sequence_step = Column(Integer, default=0)
    last_message_sent = Column(DateTime, nullable=True)
    response_received = Column(DateTime, nullable=True)
    meeting_booked = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    campaign = relationship("Campaign", back_populates="campaign_leads")
    lead = relationship("Lead", back_populates="campaign_leads")


class Message(Base):
    """Message model for storing sent messages and responses."""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)
    
    message_type = Column(String(50), nullable=False)  # email, linkedin, sms
    direction = Column(String(20), nullable=False)  # outbound, inbound
    subject = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    
    # AI Analysis
    ai_generated = Column(Boolean, default=False)
    personalization_data = Column(JSON, nullable=True)
    sentiment_score = Column(Float, nullable=True)
    intent_classification = Column(String(100), nullable=True)
    interest_level = Column(String(50), nullable=True)  # high, medium, low, not_interested
    
    # Delivery Status
    status = Column(String(50), default="pending")  # pending, sent, delivered, bounced, failed
    sent_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    opened_at = Column(DateTime, nullable=True)
    clicked_at = Column(DateTime, nullable=True)
    
    # Response Data
    response_content = Column(Text, nullable=True)
    response_received_at = Column(DateTime, nullable=True)
    auto_reply_suggested = Column(Boolean, default=False)
    follow_up_triggered = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    lead = relationship("Lead", back_populates="messages")


# Pydantic models for API responses
class LeadResponse(BaseModel):
    """Pydantic model for lead API responses."""
    id: int
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    status: str
    icp_score: float
    lead_score: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class CampaignResponse(BaseModel):
    """Pydantic model for campaign API responses."""
    id: int
    name: str
    status: str
    total_leads: int
    emails_sent: int
    responses_received: int
    meetings_booked: int
    response_rate: float
    booking_rate: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class ICPProfileResponse(BaseModel):
    """Pydantic model for ICP profile API responses."""
    id: int
    name: str
    industry: Optional[str] = None
    company_size_min: Optional[int] = None
    company_size_max: Optional[int] = None
    locations: Optional[List[str]] = None
    job_titles: Optional[List[str]] = None
    pain_points: Optional[List[str]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
