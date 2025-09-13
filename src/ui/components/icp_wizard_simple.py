"""Simplified ICP Builder Wizard components for Streamlit UI."""

import streamlit as st
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

from src.data.database import db_manager
from src.data.models import ICPProfile, User
from src.utils.logging_config import get_logger
from src.core.icp_service import icp_service

logger = get_logger(__name__)


class ICPWizard:
    """Simplified ICP Builder Wizard for creating and managing Ideal Customer Profiles."""
    
    def __init__(self):
        self.industries = [
            "Technology", "Healthcare", "Finance", "Manufacturing", "Retail",
            "Education", "Real Estate", "Consulting", "Marketing", "E-commerce",
            "SaaS", "Non-profit", "Government", "Energy", "Transportation",
            "Media", "Entertainment", "Sports", "Food & Beverage", "Other"
        ]
        
        self.company_sizes = [
            ("1-10", "Startup (1-10 employees)"),
            ("11-50", "Small Business (11-50 employees)"),
            ("51-200", "Medium Business (51-200 employees)"),
            ("201-500", "Large Business (201-500 employees)"),
            ("501-1000", "Enterprise (501-1000 employees)"),
            ("1000+", "Large Enterprise (1000+ employees)")
        ]
        
        self.job_titles = [
            "CEO", "CTO", "CMO", "VP of Sales", "VP of Marketing", "VP of Engineering",
            "Director of Sales", "Director of Marketing", "Director of Operations",
            "Sales Manager", "Marketing Manager", "Product Manager", "Business Development",
            "Founder", "Co-Founder", "Owner", "President", "General Manager",
            "Head of Sales", "Head of Marketing", "Head of Product", "Head of Operations"
        ]
        
        self.technologies = [
            "Salesforce", "HubSpot", "Pipedrive", "Zendesk", "Slack", "Microsoft Teams",
            "Google Workspace", "Microsoft Office", "Zoom", "Calendly", "Mailchimp",
            "Shopify", "Magento", "WooCommerce", "Squarespace",
            "AWS", "Google Cloud", "Microsoft Azure", "Heroku", "DigitalOcean"
        ]
    
    def render_wizard(self) -> None:
        """Render the simplified ICP Builder Wizard."""
        st.header("🎯 ICP Builder")
        st.markdown("Define your Ideal Customer Profile to find the right leads and create targeted campaigns.")
        
        # Check if user has existing ICP profiles
        existing_profiles = self._get_existing_profiles()
        
        # Show database status
        self._show_database_status(existing_profiles)
        
        if existing_profiles:
            st.subheader("Your ICP Profiles")
            self._display_existing_profiles(existing_profiles)
            st.divider()
        
        # Create new ICP profile
        st.subheader("Create New ICP Profile")
        
        with st.form("icp_wizard_form"):
            # Step 1: Basic Information
            st.markdown("### Step 1: Basic Information")
            
            col1, col2 = st.columns(2)
            
            with col1:
                profile_name = st.text_input(
                    "ICP Profile Name",
                    placeholder="e.g., SaaS Startups",
                    help="Give your ICP profile a descriptive name"
                )
                
                industry = st.selectbox(
                    "Primary Industry",
                    [""] + self.industries,
                    help="Select the primary industry your ideal customers are in"
                )
            
            with col2:
                company_size_min = st.selectbox(
                    "Minimum Company Size",
                    [""] + [size[0] for size in self.company_sizes],
                    help="Minimum number of employees"
                )
                
                company_size_max = st.selectbox(
                    "Maximum Company Size",
                    [""] + [size[0] for size in self.company_sizes],
                    help="Maximum number of employees"
                )
            
            # Step 2: Target Audience
            st.markdown("### Step 2: Target Audience")
            
            col1, col2 = st.columns(2)
            
            with col1:
                job_titles = st.multiselect(
                    "Target Job Titles",
                    self.job_titles,
                    help="Select the job titles of your ideal customers"
                )
                
                locations = st.multiselect(
                    "Target Locations",
                    ["United States", "Canada", "United Kingdom", "Australia", "Germany", "France", "Other"],
                    help="Select the geographic locations you want to target"
                )
            
            with col2:
                technologies = st.multiselect(
                    "Technologies They Use",
                    self.technologies,
                    help="Select technologies your ideal customers likely use"
                )
            
            # Step 3: Pain Points and Goals
            st.markdown("### Step 3: Pain Points and Goals")
            
            pain_points = st.text_area(
                "Key Pain Points",
                placeholder="Enter the main challenges your ideal customers face...",
                help="Describe the problems your product/service solves"
            )
            
            goals = st.text_area(
                "Key Goals",
                placeholder="Enter the main goals your ideal customers have...",
                help="Describe what your ideal customers want to achieve"
            )
            
            # Step 4: Budget and Decision Making
            st.markdown("### Step 4: Budget and Decision Making")
            
            col1, col2 = st.columns(2)
            
            with col1:
                budget_range = st.selectbox(
                    "Budget Range",
                    ["", "Under $1,000", "$1,000 - $5,000", "$5,000 - $10,000", "$10,000 - $25,000", "$25,000+", "Unknown"],
                    help="Expected budget range for your solution"
                )
            
            with col2:
                decision_makers = st.multiselect(
                    "Decision Makers",
                    ["CEO", "CTO", "VP of Sales", "VP of Marketing", "Director", "Manager", "Individual Contributor"],
                    help="Who typically makes the buying decision"
                )
            
            # Submit button
            if st.form_submit_button("Create ICP Profile", type="primary"):
                if self._validate_form(profile_name, industry, job_titles):
                    self._create_icp_profile(
                        profile_name, industry, company_size_min, company_size_max,
                        job_titles, locations, technologies, pain_points, goals,
                        budget_range, decision_makers
                    )
                else:
                    st.error("Please fill in all required fields")
    
    def _get_existing_profiles(self) -> List[Dict]:
        """Get user's existing ICP profiles."""
        try:
            user = st.session_state.get('user')
            if not user:
                return []
            
            profiles = icp_service.get_user_icp_profiles(user['id'])
            return [
                {
                    'id': profile.id,
                    'name': profile.name,
                    'industry': profile.industry,
                    'created_at': profile.created_at
                }
                for profile in profiles
            ]
        except Exception as e:
            logger.error(f"Error getting existing profiles: {e}")
            return []
    
    def _show_database_status(self, existing_profiles: List[Dict]) -> None:
        """Show database connection and profile count status."""
        try:
            # Test database connection
            from src.data.database import db_manager
            db_healthy = db_manager.health_check()
            
            if db_healthy:
                profile_count = len(existing_profiles)
                if profile_count > 0:
                    st.success(f"✅ **Database Connected** | {profile_count} ICP Profile{'s' if profile_count != 1 else ''} saved")
                else:
                    st.info("✅ **Database Connected** | No ICP profiles yet - create your first one below!")
            else:
                st.error("❌ **Database Connection Failed** | Please check your database configuration")
                
        except Exception as e:
            logger.error(f"Error checking database status: {e}")
            st.error("Database status check failed")
    
    def _display_existing_profiles(self, profiles: List[Dict]) -> None:
        """Display existing ICP profiles."""
        for profile in profiles:
            with st.container():
                st.markdown(f"**{profile['name']}** ({profile['industry']})")
                st.write(f"**Created:** {profile['created_at'].strftime('%B %d, %Y')}")
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Edit", key=f"edit_{profile['id']}"):
                        st.session_state[f"edit_profile_{profile['id']}"] = True
                        st.rerun()
                
                with col2:
                    if st.button("Use for Campaign", key=f"use_{profile['id']}"):
                        st.session_state['selected_icp_profile'] = profile['id']
                        st.success(f"Selected {profile['name']} for your next campaign!")
                
                with col3:
                    if st.button("Delete", key=f"delete_{profile['id']}"):
                        if st.session_state.get(f"confirm_delete_{profile['id']}", False):
                            self._delete_icp_profile(profile['id'])
                            st.rerun()
                        else:
                            st.session_state[f"confirm_delete_{profile['id']}"] = True
                            st.warning("Click Delete again to confirm")
    
    def _validate_form(self, profile_name: str, industry: str, job_titles: List[str]) -> bool:
        """Validate the form data."""
        return bool(profile_name and industry and job_titles)
    
    def _create_icp_profile(self, profile_name: str, industry: str, company_size_min: str, 
                           company_size_max: str, job_titles: List[str], locations: List[str],
                           technologies: List[str], pain_points: str, goals: str,
                           budget_range: str, decision_makers: List[str]) -> None:
        """Create a new ICP profile."""
        try:
            user = st.session_state.get('user')
            if not user:
                st.error("User not authenticated")
                return
            
            # Parse company sizes
            min_size = self._parse_company_size(company_size_min) if company_size_min else None
            max_size = self._parse_company_size(company_size_max) if company_size_max else None
            
            # Create profile data
            profile_data = {
                'user_id': user['id'],
                'name': profile_name,
                'industry': industry,
                'company_size_min': min_size,
                'company_size_max': max_size,
                'job_titles': job_titles,
                'locations': locations,
                'technologies': technologies,
                'pain_points': pain_points.split('\n') if pain_points else [],
                'goals': goals.split('\n') if goals else [],
                'budget_range': budget_range,
                'decision_makers': decision_makers
            }
            
            # Create the profile
            profile = icp_service.create_icp_profile(profile_data)
            
            if profile:
                st.success(f"✅ ICP Profile '{profile_name}' created successfully!")
                st.rerun()
            else:
                st.error("Failed to create ICP profile")
                
        except Exception as e:
            logger.error(f"Error creating ICP profile: {e}")
            st.error(f"Error creating profile: {e}")
    
    def _parse_company_size(self, size_str: str) -> Optional[int]:
        """Parse company size string to integer."""
        if not size_str:
            return None
        
        # Handle different formats
        if size_str == "1000+":
            return 1000
        elif "-" in size_str:
            # Extract the maximum value from range
            parts = size_str.split("-")
            if len(parts) == 2:
                try:
                    return int(parts[1])
                except ValueError:
                    return None
        
        try:
            return int(size_str)
        except ValueError:
            return None
    
    def _delete_icp_profile(self, profile_id: int) -> bool:
        """Delete an ICP profile."""
        try:
            success = icp_service.delete_icp_profile(profile_id)
            if success:
                logger.info(f"Deleted ICP profile: {profile_id}")
            return success
        except Exception as e:
            logger.error(f"Error deleting ICP profile: {e}")
            return False


def render_icp_builder_page():
    """Render the ICP Builder page."""
    wizard = ICPWizard()
    wizard.render_wizard()
