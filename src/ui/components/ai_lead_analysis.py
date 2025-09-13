"""AI-powered lead analysis components for Streamlit UI."""

import streamlit as st
from typing import Dict, List, Optional, Tuple
import pandas as pd
from datetime import datetime

from src.data.database import db_manager
from src.data.models import Lead, ICPProfile
from src.core.icp_service import icp_service
from src.core.ai_icp_service import ai_icp_service
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class AILeadAnalysis:
    """AI-powered lead analysis and scoring component."""
    
    def __init__(self):
        self.icp_service = icp_service
        self.ai_service = ai_icp_service
    
    def render_ai_lead_analysis(self) -> None:
        """Render the AI lead analysis page."""
        st.header("🤖 AI-Powered Lead Analysis")
        st.markdown("Analyze your leads with AI-enhanced scoring and intelligent insights.")
        
        # Check AI configuration and show warning if needed
        if not self.ai_service.is_configured:
            st.warning(self.ai_service._show_configuration_warning())
            st.info("💡 **Limited Mode**: You can still use traditional lead scoring below.")
        
        # Check if user has leads and ICP profiles
        user = st.session_state.get('user')
        if not user:
            st.error("Please log in to access lead analysis")
            return
        
        # Get user's ICP profiles
        icp_profiles = self.icp_service.get_user_icp_profiles(user['id'])
        if not icp_profiles:
            st.warning("No ICP profiles found. Please create an ICP profile first.")
            return
        
        # ICP Profile Selection
        st.subheader("Select ICP Profile for Analysis")
        icp_options = {f"{profile.name} ({profile.industry})": profile.id for profile in icp_profiles}
        selected_icp_name = st.selectbox(
            "Choose ICP Profile",
            options=list(icp_options.keys()),
            help="Select the ICP profile to analyze leads against"
        )
        
        if not selected_icp_name:
            return
        
        selected_icp_id = icp_options[selected_icp_name]
        selected_icp = next(p for p in icp_profiles if p.id == selected_icp_id)
        
        # Analysis Options
        col1, col2 = st.columns(2)
        
        with col1:
            min_score = st.slider(
                "Minimum Score Filter",
                min_value=0,
                max_value=100,
                value=50,
                help="Only show leads with scores above this threshold"
            )
        
        with col2:
            if st.button("🔄 Refresh Analysis", type="primary"):
                st.rerun()
        
        # Perform Analysis
        if st.button("🚀 Run Analysis", type="primary"):
            with st.spinner("Analyzing your leads..."):
                self._run_lead_analysis(user['id'], selected_icp, min_score)
    
    def _run_lead_analysis(self, user_id: int, icp_profile: ICPProfile, min_score: int) -> None:
        """Run the lead analysis."""
        try:
            # Get all leads for the user
            with db_manager.get_session() as session:
                leads = session.query(Lead).filter(Lead.user_id == user_id).all()
            
            if not leads:
                st.warning("No leads found for analysis")
                return
            
            st.subheader(f"Analysis Results for {icp_profile.name}")
            st.info(f"Analyzing {len(leads)} leads against ICP profile")
            
            # Perform traditional analysis
            self._display_traditional_analysis(leads, icp_profile, min_score)
                
        except Exception as e:
            logger.error(f"Error running lead analysis: {e}")
            st.error(f"Error running analysis: {e}")
    
    
    def _display_traditional_analysis(self, leads: List[Lead], icp_profile: ICPProfile, min_score: int) -> None:
        """Display traditional lead analysis results."""
        st.markdown("### 📈 Traditional Lead Scoring")
        
        # Calculate traditional scores
        scored_leads = []
        for lead in leads:
            score = self.icp_service.calculate_lead_icp_score(lead, icp_profile)
            if score >= min_score:
                scored_leads.append((lead, score))
        
        if not scored_leads:
            st.warning(f"No leads found with score >= {min_score}")
            return
        
        # Sort by score
        scored_leads.sort(key=lambda x: x[1], reverse=True)
        
        # Create DataFrame for display
        data = []
        for lead, score in scored_leads:
            data.append({
                "Name": lead.name,
                "Company": lead.company,
                "Industry": lead.industry,
                "Job Title": lead.job_title,
                "Location": lead.location,
                "Company Size": lead.company_size,
                "Score": f"{score}%"
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        
        # Summary statistics
        scores = [score for _, score in scored_leads]
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Leads", len(scored_leads))
        with col2:
            st.metric("Average Score", f"{sum(scores)/len(scores):.1f}%")
        with col3:
            st.metric("High Score Leads (80%+)", len([s for s in scores if s >= 80]))
        with col4:
            st.metric("Low Score Leads (<50%)", len([s for s in scores if s < 50]))
    


def render_ai_lead_analysis_page():
    """Render the AI lead analysis page."""
    analyzer = AILeadAnalysis()
    analyzer.render_ai_lead_analysis()
