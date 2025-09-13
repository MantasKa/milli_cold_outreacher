"""
ICP Management Interface Component
Streamlit interface for managing ICP profiles and generating leads
"""
import streamlit as st
import pandas as pd
import json
import asyncio
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Import AI components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.ai_orchestrator import AIOrchestrator

def run_async(coro):
    """Helper function to run async code in Streamlit"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an event loop, create a task
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, coro)
                return future.result()
        else:
            return asyncio.run(coro)
    except RuntimeError:
        # Fallback to asyncio.run
        return asyncio.run(coro)

class ICPManagementInterface:
    """ICP Management Interface for Streamlit"""
    
    def __init__(self):
        self.orchestrator = AIOrchestrator()
        self.api_base_url = "http://localhost:8000/api/ai"
    
    def render_interface(self):
        """Render the main ICP management interface"""
        st.title("🎯 ICP Management")
        st.markdown("Manage your Ideal Customer Profiles and generate leads")
        
        # Sidebar for navigation
        with st.sidebar:
            st.header("Navigation")
            page = st.selectbox(
                "Select Page",
                ["ICP List", "Lead Generation", "Analytics", "Settings"]
            )
        
        # Main content based on selected page
        if page == "ICP List":
            self._render_icp_list_page()
        elif page == "Lead Generation":
            self._render_lead_generation_page()
        elif page == "Analytics":
            self._render_analytics_page()
        elif page == "Settings":
            self._render_settings_page()
    
    def _render_icp_list_page(self):
        """Render ICP list page"""
        st.header("📋 ICP Profiles")
        st.markdown("View and manage your Ideal Customer Profiles")
        
        # Load ICP profiles
        icp_profiles = self._load_icp_profiles()
        
        if not icp_profiles:
            st.warning("No ICP profiles found. Create your first ICP profile to get started.")
            if st.button("Create New ICP Profile", type="primary"):
                st.switch_page("pages/icp_builder.py")
            return
        
        # Display ICP profiles in cards
        for i, profile in enumerate(icp_profiles):
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.subheader(f"🎯 {profile['name']}")
                    if profile.get('description'):
                        st.write(profile['description'])
                    
                    # Display key metrics
                    col1_1, col1_2, col1_3 = st.columns(3)
                    with col1_1:
                        st.metric("AI Confidence", f"{profile.get('ai_confidence_score', 0):.2f}")
                    with col1_2:
                        st.metric("AI Generated", "Yes" if profile.get('ai_generated') else "No")
                    with col1_3:
                        created_date = profile.get('created_at', '').split('T')[0] if profile.get('created_at') else 'Unknown'
                        st.metric("Created", created_date)
                
                with col2:
                    if st.button(f"Generate Leads", key=f"generate_{profile['id']}", type="primary"):
                        st.session_state.selected_icp = profile
                        st.rerun()
                
                with col3:
                    if st.button(f"View Details", key=f"details_{profile['id']}"):
                        st.session_state.show_icp_details = profile['id']
                        st.rerun()
                
                # Show detailed view if selected
                if st.session_state.get('show_icp_details') == profile['id']:
                    self._render_icp_details(profile)
                
                st.divider()
    
    def _render_lead_generation_page(self):
        """Render lead generation page"""
        st.header("🚀 Lead Generation")
        st.markdown("Generate leads from your ICP profiles")
        
        # Load ICP profiles
        icp_profiles = self._load_icp_profiles()
        
        if not icp_profiles:
            st.warning("No ICP profiles found. Create an ICP profile first.")
            return
        
        # ICP selection
        icp_options = {f"{p['name']} (ID: {p['id']})": p for p in icp_profiles}
        selected_icp_name = st.selectbox(
            "Select ICP Profile",
            options=list(icp_options.keys()),
            key="icp_selection"
        )
        
        if selected_icp_name:
            selected_icp = icp_options[selected_icp_name]
            
            # Search parameters form
            with st.form("lead_generation_form"):
                st.subheader("Search Parameters")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    max_leads = st.number_input(
                        "Maximum Leads to Find",
                        min_value=10,
                        max_value=1000,
                        value=100,
                        help="Maximum number of leads to discover"
                    )
                    
                    search_depth = st.selectbox(
                        "Search Depth",
                        ["Shallow", "Medium", "Deep"],
                        index=1,
                        help="How thoroughly to search for leads"
                    )
                
                with col2:
                    include_social_media = st.checkbox(
                        "Include Social Media",
                        value=True,
                        help="Search social media platforms"
                    )
                    
                    include_web_search = st.checkbox(
                        "Include Web Search",
                        value=True,
                        help="Search the web for leads"
                    )
                
                # Advanced options
                with st.expander("Advanced Options"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        min_confidence = st.slider(
                            "Minimum Confidence Score",
                            0.0, 1.0, 0.6, 0.1,
                            help="Minimum confidence score for lead validation"
                        )
                        
                        search_timeout = st.number_input(
                            "Search Timeout (seconds)",
                            min_value=30,
                            max_value=300,
                            value=120,
                            help="Maximum time to spend searching"
                        )
                    
                    with col2:
                        enable_validation = st.checkbox(
                            "Enable AI Validation",
                            value=True,
                            help="Use AI to validate discovered leads"
                        )
                        
                        save_to_database = st.checkbox(
                            "Save to Database",
                            value=True,
                            help="Save discovered leads to database"
                        )
                
                # Submit button
                submitted = st.form_submit_button("Generate Leads", type="primary")
                
                if submitted:
                    # Prepare search parameters
                    search_params = {
                        "max_leads": max_leads,
                        "search_depth": search_depth.lower(),
                        "include_social_media": include_social_media,
                        "include_web_search": include_web_search,
                        "min_confidence": min_confidence,
                        "search_timeout": search_timeout,
                        "enable_validation": enable_validation,
                        "save_to_database": save_to_database
                    }
                    
                    # Generate leads
                    with st.spinner("Generating leads... This may take a few minutes."):
                        result = self._generate_leads_from_icp(selected_icp['id'], search_params)
                    
                    if result:
                        self._display_lead_generation_results(result)
    
    def _render_analytics_page(self):
        """Render analytics page"""
        st.header("📊 ICP Analytics")
        st.markdown("Analyze performance of your ICP profiles")
        
        # Load ICP profiles
        icp_profiles = self._load_icp_profiles()
        
        if not icp_profiles:
            st.warning("No ICP profiles found.")
            return
        
        # ICP selection for analytics
        icp_options = {f"{p['name']} (ID: {p['id']})": p for p in icp_profiles}
        selected_icp_name = st.selectbox(
            "Select ICP Profile for Analytics",
            options=list(icp_options.keys()),
            key="analytics_icp_selection"
        )
        
        if selected_icp_name:
            selected_icp = icp_options[selected_icp_name]
            self._render_icp_analytics(selected_icp)
    
    def _render_settings_page(self):
        """Render settings page"""
        st.header("⚙️ Settings")
        st.markdown("Configure ICP management settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("API Configuration")
            api_url = st.text_input(
                "API Base URL",
                value=self.api_base_url,
                help="Base URL for the API endpoints"
            )
            
            if st.button("Update API URL"):
                self.api_base_url = api_url
                st.success("API URL updated!")
        
        with col2:
            st.subheader("Default Settings")
            default_max_leads = st.number_input(
                "Default Max Leads",
                min_value=10,
                max_value=1000,
                value=100
            )
            
            default_confidence = st.slider(
                "Default Confidence Threshold",
                0.0, 1.0, 0.6, 0.1
            )
    
    def _load_icp_profiles(self) -> List[Dict[str, Any]]:
        """Load ICP profiles from API"""
        try:
            response = requests.get(f"{self.api_base_url}/icp/profiles")
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Failed to load ICP profiles: {response.status_code}")
                return []
        except Exception as e:
            st.error(f"Error loading ICP profiles: {str(e)}")
            return []
    
    def _generate_leads_from_icp(self, icp_id: int, search_params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate leads from ICP profile"""
        try:
            response = requests.post(
                f"{self.api_base_url}/icp/{icp_id}/generate-leads",
                json=search_params
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Failed to generate leads: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Error generating leads: {str(e)}")
            return None
    
    def _display_lead_generation_results(self, result: Dict[str, Any]):
        """Display lead generation results"""
        st.success("Lead generation completed!")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Leads Found", result.get('total_leads_found', 0))
        
        with col2:
            st.metric("High Quality Leads", result.get('high_quality_leads', 0))
        
        with col3:
            st.metric("Discovery Time", f"{result.get('discovery_time', 0):.1f}s")
        
        with col4:
            filter_rate = result.get('workflow_metrics', {}).get('filter_rate', 0)
            st.metric("Filter Rate", f"{filter_rate:.1%}")
        
        # Display discovered leads
        if result.get('discovered_leads'):
            st.subheader("Discovered Leads")
            
            leads_data = []
            for lead in result['discovered_leads']:
                leads_data.append({
                    'Name': lead.get('name', 'Unknown'),
                    'Company': lead.get('company', 'Unknown'),
                    'Title': lead.get('title', 'Unknown'),
                    'Email': lead.get('email', 'Unknown'),
                    'Confidence': f"{lead.get('confidence_score', 0):.2f}",
                    'Source': lead.get('source', 'Unknown')
                })
            
            df = pd.DataFrame(leads_data)
            st.dataframe(df, use_container_width=True)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download Leads as CSV",
                data=csv,
                file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        # Display search strategies
        if result.get('search_strategies'):
            st.subheader("Search Strategies Used")
            for strategy in result['search_strategies']:
                st.write(f"**{strategy.get('name', 'Unknown Strategy')}**: {strategy.get('description', 'No description')}")
    
    def _render_icp_details(self, profile: Dict[str, Any]):
        """Render detailed ICP profile information"""
        st.subheader("Profile Details")
        
        # Basic information
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Name**: {profile['name']}")
            st.write(f"**Description**: {profile.get('description', 'No description')}")
            st.write(f"**AI Generated**: {'Yes' if profile.get('ai_generated') else 'No'}")
            st.write(f"**Confidence Score**: {profile.get('ai_confidence_score', 0):.2f}")
        
        with col2:
            st.write(f"**Created**: {profile.get('created_at', 'Unknown')}")
            st.write(f"**Updated**: {profile.get('updated_at', 'Unknown')}")
        
        # Target demographics
        if profile.get('target_demographics'):
            st.subheader("Target Demographics")
            demographics = profile['target_demographics']
            if isinstance(demographics, dict):
                for key, value in demographics.items():
                    st.write(f"**{key.replace('_', ' ').title()}**: {value}")
        
        # Pain points
        if profile.get('pain_points'):
            st.subheader("Pain Points")
            pain_points = profile['pain_points']
            if isinstance(pain_points, list):
                for point in pain_points:
                    st.write(f"• {point}")
        
        # Decision makers
        if profile.get('decision_makers'):
            st.subheader("Decision Makers")
            decision_makers = profile['decision_makers']
            if isinstance(decision_makers, dict):
                for key, value in decision_makers.items():
                    st.write(f"**{key.replace('_', ' ').title()}**: {value}")
    
    def _render_icp_analytics(self, profile: Dict[str, Any]):
        """Render ICP analytics"""
        st.subheader(f"Analytics for {profile['name']}")
        
        # Performance metrics
        if profile.get('performance_metrics'):
            metrics = profile['performance_metrics']
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Leads Generated", metrics.get('total_leads', 0))
                st.metric("Conversion Rate", f"{metrics.get('conversion_rate', 0):.1%}")
            
            with col2:
                st.metric("Average Quality Score", f"{metrics.get('avg_quality_score', 0):.2f}")
                st.metric("Last Activity", metrics.get('last_activity', 'Never'))
        
        # Charts
        if profile.get('performance_metrics', {}).get('quality_distribution'):
            st.subheader("Quality Distribution")
            quality_data = profile['performance_metrics']['quality_distribution']
            
            fig = px.bar(
                x=list(quality_data.keys()),
                y=list(quality_data.values()),
                title="Lead Quality Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

def main():
    """Main function to run the ICP management interface"""
    interface = ICPManagementInterface()
    interface.render_interface()

if __name__ == "__main__":
    main()
