"""ICP Builder Wizard components for Streamlit UI."""

import streamlit as st
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

from src.data.database import db_manager
from src.data.models import ICPProfile, User
from src.utils.logging_config import get_logger
from src.core.icp_service import icp_service
from src.core.ai_icp_service import ai_icp_service, AISuggestion, ICPAnalysis

logger = get_logger(__name__)


class ICPWizard:
    """ICP Builder Wizard for creating and managing Ideal Customer Profiles."""
    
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
        
        self.pain_points = [
            "Lead Generation", "Customer Acquisition", "Sales Process Optimization",
            "Marketing Automation", "Customer Retention", "Revenue Growth",
            "Cost Reduction", "Process Efficiency", "Team Productivity",
            "Data Management", "Analytics & Reporting", "Customer Support",
            "Competitive Advantage", "Digital Transformation", "Scalability",
            "Compliance", "Security", "Integration Challenges", "Training & Onboarding"
        ]
        
        self.budget_ranges = [
            ("0-1k", "Under $1,000/month"),
            ("1k-5k", "$1,000 - $5,000/month"),
            ("5k-10k", "$5,000 - $10,000/month"),
            ("10k-25k", "$10,000 - $25,000/month"),
            ("25k-50k", "$25,000 - $50,000/month"),
            ("50k+", "Over $50,000/month")
        ]
        
        self.technologies = [
            "Salesforce", "HubSpot", "Pipedrive", "Zoho", "Microsoft Dynamics",
            "Slack", "Microsoft Teams", "Zoom", "Google Workspace", "Office 365",
            "Mailchimp", "Constant Contact", "ActiveCampaign", "Marketo", "Pardot",
            "WordPress", "Shopify", "Magento", "WooCommerce", "Squarespace",
            "AWS", "Google Cloud", "Microsoft Azure", "Heroku", "DigitalOcean"
        ]
    
    def render_wizard(self) -> None:
        """Render the complete ICP Builder Wizard."""
        st.header("🎯 ICP Builder Wizard")
        st.markdown("Define your Ideal Customer Profile to find the right leads and create targeted campaigns.")
        
        # Check if user has existing ICP profiles
        existing_profiles = self._get_existing_profiles()
        
        # Show database status
        self._show_database_status(existing_profiles)
        
        if existing_profiles:
            st.subheader("Your ICP Profiles")
            self._display_existing_profiles(existing_profiles)
            st.divider()
        
        # ICP Builder
        st.subheader("🎯 ICP Builder")
        
        # Create new ICP profile
        st.subheader("Create New ICP Profile")
        
        with st.form("icp_wizard_form"):
            # Step 1: Basic Information
            st.markdown("### Step 1: Basic Information")
            
            col1, col2 = st.columns(2)
            with col1:
                profile_name = st.text_input(
                    "Profile Name *",
                    placeholder="e.g., SaaS Startups, Healthcare SMBs",
                    help="Give your ICP profile a descriptive name"
                )
            
            with col2:
                industry = st.selectbox(
                    "Primary Industry *",
                    [""] + self.industries,
                    help="Select the main industry your ideal customers are in"
                )
                
                # AI Industry Insights
                if industry:
                    self._show_industry_insights(industry)
            
            st.divider()
            
            # Step 2: Company Size
            st.markdown("### Step 2: Company Size")
            
            col1, col2 = st.columns(2)
            with col1:
                company_size_min = st.selectbox(
                    "Minimum Company Size",
                    [""] + [size[0] for size in self.company_sizes],
                    help="Minimum number of employees"
                )
            
            with col2:
                company_size_max = st.selectbox(
                    "Maximum Company Size",
                    [""] + [size[0] for size in self.company_sizes],
                    help="Maximum number of employees"
                )
            
            st.divider()
            
            # Step 3: Location Targeting
            st.markdown("### Step 3: Location Targeting")
            
            locations = st.multiselect(
                "Target Locations",
                [
                    "United States", "Canada", "United Kingdom", "Germany", "France",
                    "Australia", "Netherlands", "Sweden", "Norway", "Denmark",
                    "Singapore", "Japan", "South Korea", "India", "Brazil",
                    "Mexico", "Argentina", "Chile", "South Africa", "Israel"
                ],
                help="Select countries/regions where your ideal customers are located"
            )
            
            st.divider()
            
            # Step 4: Job Titles & Roles
            st.markdown("### Step 4: Target Job Titles & Roles")
            
            # Show AI suggestions for job titles
            if 'suggested_job_titles' in st.session_state and st.session_state['suggested_job_titles']:
                st.info(f"💡 **AI Suggested Job Titles:** {', '.join(st.session_state['suggested_job_titles'])}")
            
            job_titles = st.multiselect(
                "Target Job Titles",
                self.job_titles,
                help="Select the job titles of decision makers you want to reach"
            )
            
            # Allow custom job titles
            custom_titles = st.text_area(
                "Additional Job Titles",
                placeholder="Enter additional job titles, one per line",
                help="Add any specific job titles not in the list above"
            )
            
            if custom_titles:
                custom_titles_list = [title.strip() for title in custom_titles.split('\n') if title.strip()]
                job_titles.extend(custom_titles_list)
            
            st.divider()
            
            # Step 5: Pain Points
            st.markdown("### Step 5: Pain Points & Challenges")
            
            # Show AI suggestions for pain points
            if 'suggested_pain_points' in st.session_state and st.session_state['suggested_pain_points']:
                st.info(f"💡 **AI Suggested Pain Points:** {', '.join(st.session_state['suggested_pain_points'])}")
            
            pain_points = st.multiselect(
                "Primary Pain Points",
                self.pain_points,
                help="Select the main challenges your ideal customers face"
            )
            
            # Allow custom pain points
            custom_pain_points = st.text_area(
                "Additional Pain Points",
                placeholder="Enter additional pain points, one per line",
                help="Add any specific pain points not in the list above"
            )
            
            if custom_pain_points:
                custom_pain_points_list = [point.strip() for point in custom_pain_points.split('\n') if point.strip()]
                pain_points.extend(custom_pain_points_list)
            
            st.divider()
            
            # Step 6: Budget & Technology
            st.markdown("### Step 6: Budget & Technology Stack")
            
            col1, col2 = st.columns(2)
            with col1:
                budget_range = st.selectbox(
                    "Expected Budget Range",
                    [""] + [budget[0] for budget in self.budget_ranges],
                    help="Expected monthly budget for your solution"
                )
            
            with col2:
                # Show AI suggestions for technology stack
                if 'suggested_technologies' in st.session_state and st.session_state['suggested_technologies']:
                    st.info(f"💡 **AI Suggested Technologies:** {', '.join(st.session_state['suggested_technologies'])}")
                
                technology_stack = st.multiselect(
                    "Current Technology Stack",
                    self.technologies,
                    help="Technologies your ideal customers currently use"
                )
            
            st.divider()
            
            # Step 7: Additional Criteria
            st.markdown("### Step 7: Additional Criteria")
            
            additional_criteria = st.text_area(
                "Additional Criteria",
                placeholder="Any other specific criteria for your ideal customers...",
                help="Add any other specific requirements or characteristics"
            )
            
            # Submit button
            submitted = st.form_submit_button("Create ICP Profile", type="primary")
            
            if submitted:
                if not profile_name or not industry:
                    st.error("Please fill in the required fields (Profile Name and Industry)")
                else:
                    # Process form data
                    icp_data = {
                        "name": profile_name,
                        "industry": industry,
                        "company_size_min": self._parse_company_size(company_size_min) if company_size_min else None,
                        "company_size_max": self._parse_company_size(company_size_max) if company_size_max else None,
                        "locations": locations,
                        "job_titles": job_titles,
                        "pain_points": pain_points,
                        "budget_range": budget_range,
                        "technology_stack": technology_stack,
                        "additional_criteria": additional_criteria
                    }
                    
                    # Save ICP profile
                    success = self._save_icp_profile(icp_data)
                    
                    if success:
                        # Show detailed success message
                        st.success(f"✅ ICP Profile '{profile_name}' created successfully!")
                        
                        # Show profile details
                        with st.expander("📋 Profile Details", expanded=True):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**Name:** {icp_data['name']}")
                                st.write(f"**Industry:** {icp_data['industry']}")
                                if icp_data.get('company_size_min') and icp_data.get('company_size_max'):
                                    st.write(f"**Company Size:** {icp_data['company_size_min']}-{icp_data['company_size_max']} employees")
                            with col2:
                                st.write(f"**Locations:** {', '.join(icp_data.get('locations', []))}")
                                st.write(f"**Job Titles:** {len(icp_data.get('job_titles', []))} selected")
                                st.write(f"**Pain Points:** {len(icp_data.get('pain_points', []))} identified")
                        
                        # Generate and display AI filtering prompt
                        self._render_ai_filtering_prompt(icp_data)
                        
                        # Verify database save
                        self._verify_database_save(profile_name)
                        
                        st.rerun()
                    else:
                        st.error("❌ Failed to create ICP profile. Please try again.")
    
    def _get_existing_profiles(self) -> List[Dict]:
        """Get existing ICP profiles for the current user."""
        try:
            user = st.session_state.get('user')
            if not user:
                return []
            
            profiles = icp_service.get_user_icp_profiles(user['id'])
            
            return [
                {
                    "id": profile.id,
                    "name": profile.name,
                    "industry": profile.industry,
                    "company_size_min": profile.company_size_min,
                    "company_size_max": profile.company_size_max,
                    "locations": profile.locations or [],
                    "job_titles": profile.job_titles or [],
                    "pain_points": profile.pain_points or [],
                    "created_at": profile.created_at
                }
                for profile in profiles
            ]
        except Exception as e:
            logger.error(f"Error fetching existing profiles: {e}")
            return []
    
    def _display_existing_profiles(self, profiles: List[Dict]) -> None:
        """Display existing ICP profiles in a nice format."""
        for profile in profiles:
            with st.expander(f"📋 {profile['name']} ({profile['industry']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Industry:** {profile['industry']}")
                    if profile['company_size_min'] and profile['company_size_max']:
                        st.write(f"**Company Size:** {profile['company_size_min']}-{profile['company_size_max']} employees")
                    elif profile['company_size_min']:
                        st.write(f"**Company Size:** {profile['company_size_min']}+ employees")
                    elif profile['company_size_max']:
                        st.write(f"**Company Size:** Up to {profile['company_size_max']} employees")
                    
                    if profile['locations']:
                        st.write(f"**Locations:** {', '.join(profile['locations'])}")
                
                with col2:
                    if profile['job_titles']:
                        st.write(f"**Job Titles:** {', '.join(profile['job_titles'][:3])}")
                        if len(profile['job_titles']) > 3:
                            st.write(f"*...and {len(profile['job_titles']) - 3} more*")
                    
                    if profile['pain_points']:
                        st.write(f"**Pain Points:** {', '.join(profile['pain_points'][:3])}")
                        if len(profile['pain_points']) > 3:
                            st.write(f"*...and {len(profile['pain_points']) - 3} more*")
                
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
    
    def _parse_company_size(self, size_str: str) -> Optional[int]:
        """Parse company size string to integer."""
        if not size_str:
            return None
        
        try:
            if size_str.endswith('+'):
                return int(size_str[:-1])
            elif '-' in size_str:
                return int(size_str.split('-')[0])
            else:
                return int(size_str)
        except ValueError:
            return None
    
    def _save_icp_profile(self, icp_data: Dict) -> bool:
        """Save ICP profile to database."""
        try:
            user = st.session_state.get('user')
            if not user:
                st.error("User not authenticated")
                return False
            
            # Validate data
            is_valid, errors = icp_service.validate_icp_data(icp_data)
            if not is_valid:
                for error in errors:
                    st.error(error)
                return False
            
            # Create ICP profile
            icp_profile = icp_service.create_icp_profile(user['id'], icp_data)
            
            if icp_profile:
                logger.info(f"Created ICP profile: {icp_data['name']}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Error saving ICP profile: {e}")
            return False
    
    def _delete_icp_profile(self, profile_id: int) -> bool:
        """Delete ICP profile from database."""
        try:
            user = st.session_state.get('user')
            if not user:
                return False
            
            success = icp_service.delete_icp_profile(profile_id, user['id'])
            if success:
                logger.info(f"Deleted ICP profile: {profile_id}")
            return success
        except Exception as e:
            logger.error(f"Error deleting ICP profile: {e}")
            return False
    
    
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
                st.error("❌ **Database Connection Failed** - Please check your database configuration")
                # Show debug info
                st.error("Debug: Check if the database file exists and is accessible")
                
        except Exception as e:
            logger.error(f"Error checking database status: {e}")
            st.error(f"❌ **Database Error:** {str(e)}")
            st.info("💡 **Troubleshooting:** Try refreshing the page or check the logs for more details")
    
    def _run_database_check(self) -> None:
        """Run a comprehensive database check."""
        try:
            user = st.session_state.get('user')
            if not user:
                st.error("❌ No user session found")
                return
            
            # Check database connection
            from src.data.database import db_manager
            db_healthy = db_manager.health_check()
            
            if not db_healthy:
                st.error("❌ Database connection failed")
                return
            
            st.success("✅ Database connection successful")
            
            # Get user's profiles
            profiles = icp_service.get_user_icp_profiles(user['id'])
            
            st.info(f"📊 **User ID:** {user['id']}")
            st.info(f"📊 **Total ICP Profiles:** {len(profiles)}")
            
            if profiles:
                st.write("**Saved Profiles:**")
                for i, profile in enumerate(profiles, 1):
                    st.write(f"{i}. **{profile.name}** (ID: {profile.id}) - {profile.industry}")
                    st.write(f"   - Created: {profile.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                    st.write(f"   - Company Size: {profile.company_size_min or 'N/A'}-{profile.company_size_max or 'N/A'}")
                    st.write(f"   - Locations: {len(profile.locations or [])} selected")
                    st.write(f"   - Job Titles: {len(profile.job_titles or [])} selected")
                    st.write("---")
            else:
                st.warning("⚠️ No ICP profiles found in database")
                
        except Exception as e:
            logger.error(f"Error running database check: {e}")
            st.error(f"❌ Database check failed: {e}")
    
    def _test_database_connection(self) -> None:
        """Test basic database connection."""
        try:
            from src.data.database import db_manager
            from src.config.settings import get_settings
            
            settings = get_settings()
            st.info(f"🔧 **Database URL:** {settings.database_url}")
            
            # Test connection
            db_healthy = db_manager.health_check()
            
            if db_healthy:
                st.success("✅ **Database Connection Test: PASSED**")
                
                # Test table creation
                try:
                    from src.data.database import init_database
                    init_database()
                    st.success("✅ **Table Creation Test: PASSED**")
                except Exception as e:
                    st.error(f"❌ **Table Creation Test: FAILED** - {e}")
                
                # Test basic query
                try:
                    with db_manager.get_session() as session:
                        from sqlalchemy import text
                        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
                        tables = [row[0] for row in result.fetchall()]
                        st.success(f"✅ **Query Test: PASSED** - Found {len(tables)} tables")
                        st.info(f"📋 **Tables:** {', '.join(tables)}")
                except Exception as e:
                    st.error(f"❌ **Query Test: FAILED** - {e}")
                    
            else:
                st.error("❌ **Database Connection Test: FAILED**")
                st.error("Check if the database file exists and is accessible")
                
        except Exception as e:
            logger.error(f"Error testing database connection: {e}")
            st.error(f"❌ **Connection Test Error:** {e}")
    
    def _render_ai_suggestions_controls(self) -> None:
        """Render AI suggestions controls (inside expander)."""
        st.markdown("### 🧠 Get AI-Powered ICP Suggestions")
        st.markdown("Let AI help you build a more effective ICP profile based on industry best practices.")
        
        # Check AI configuration and show warning if needed
        if not ai_icp_service.is_configured:
            st.warning(ai_icp_service._show_configuration_warning())
            st.info("💡 **Limited Mode**: You can still use industry-specific suggestions below.")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            ai_industry = st.selectbox(
                "Select Industry for AI Analysis",
                [""] + self.industries,
                key="ai_industry_select",
                help="Choose an industry to get AI-powered suggestions"
            )
        
        with col2:
            if st.button("🤖 Get AI Suggestions", key="get_ai_suggestions"):
                if ai_industry:
                    with st.spinner("AI is analyzing your industry and generating suggestions..."):
                        suggestions = ai_icp_service.generate_icp_suggestions(ai_industry)
                        st.session_state['ai_suggestions'] = suggestions
                        st.session_state['ai_industry'] = ai_industry
                        st.rerun()  # Refresh to show suggestions
                else:
                    st.warning("Please select an industry first")
    
    def _render_ai_suggestions_display(self) -> None:
        """Render AI suggestions display (outside expander)."""
        # Display AI suggestions
        if 'ai_suggestions' in st.session_state:
            suggestions = st.session_state['ai_suggestions']
            
            # Ensure suggestions is a list and not None
            if not isinstance(suggestions, list):
                suggestions = []
            
            if suggestions and len(suggestions) > 0:
                st.markdown("### 💡 AI Suggestions")
                
                try:
                    for i, suggestion in enumerate(suggestions):
                        # Ensure suggestion has required attributes
                        if not hasattr(suggestion, 'category') or not hasattr(suggestion, 'confidence'):
                            continue
                            
                        with st.expander(f"🎯 {suggestion.category} - Confidence: {suggestion.confidence:.0%}"):
                            st.write(f"**Suggestion:** {suggestion.suggestion}")
                            st.write(f"**Reasoning:** {suggestion.reasoning}")
                            
                            # Add apply button
                            if st.button(f"Apply Suggestion", key=f"apply_suggestion_{i}"):
                                self._apply_ai_suggestion(suggestion)
                                st.success("Suggestion applied! Check the form below.")
                                st.rerun()
                except Exception as e:
                    logger.error(f"Error displaying AI suggestions: {e}")
                    st.error("Error displaying AI suggestions. Please try again.")
            else:
                st.info("No AI suggestions available. This may be due to AI configuration issues.")
    
    def _show_industry_insights(self, industry: str) -> None:
        """Show AI-powered industry insights."""
        try:
            # Get industry-specific insights
            insights = ai_icp_service.industry_insights.get(industry, {})
            
            if insights:
                with st.container():
                    st.info(f"💡 **{industry} Industry Insights**")
                    
                    if insights.get("common_pain_points"):
                        st.write("**Common Pain Points:**")
                        for pain_point in insights["common_pain_points"][:3]:
                            st.write(f"• {pain_point}")
                    
                    if insights.get("typical_roles"):
                        st.write("**Key Decision Makers:**")
                        for role in insights["typical_roles"][:3]:
                            st.write(f"• {role}")
                    
                    if insights.get("technologies"):
                        st.write("**Popular Technologies:**")
                        for tech in insights["technologies"][:3]:
                            st.write(f"• {tech}")
        except Exception as e:
            logger.error(f"Error showing industry insights: {e}")
    
    def _apply_ai_suggestion(self, suggestion: AISuggestion) -> None:
        """Apply an AI suggestion to the form."""
        # Store the suggestion in session state for the form to use
        if 'applied_suggestions' not in st.session_state:
            st.session_state['applied_suggestions'] = []
        
        # Add the suggestion to applied suggestions
        st.session_state['applied_suggestions'].append({
            'category': suggestion.category,
            'suggestion': suggestion.suggestion,
            'reasoning': suggestion.reasoning,
            'applied_at': datetime.now().strftime("%H:%M:%S")
        })
        
        # Show success message with specific guidance
        st.success(f"✅ **{suggestion.category} Suggestion Applied!**")
        st.info(f"💡 **Next Step:** Scroll down to the form and look for the '{suggestion.category}' section to implement: *{suggestion.suggestion}*")
        
        # Store suggestion for form pre-population
        self._store_suggestion_for_form(suggestion)
    
    def _store_suggestion_for_form(self, suggestion: AISuggestion) -> None:
        """Store suggestion data for form pre-population."""
        # Store category-specific suggestions for form enhancement
        if suggestion.category == "Pain Points":
            if 'suggested_pain_points' not in st.session_state:
                st.session_state['suggested_pain_points'] = []
            # Extract pain point from suggestion text
            pain_point = suggestion.suggestion.replace("Consider adding '", "").replace("' as a key pain point", "")
            if pain_point not in st.session_state['suggested_pain_points']:
                st.session_state['suggested_pain_points'].append(pain_point)
        
        elif suggestion.category == "Job Titles":
            if 'suggested_job_titles' not in st.session_state:
                st.session_state['suggested_job_titles'] = []
            # Extract job title from suggestion text
            job_title = suggestion.suggestion.replace("Add '", "").replace("' to your target job titles", "")
            if job_title not in st.session_state['suggested_job_titles']:
                st.session_state['suggested_job_titles'].append(job_title)
        
        elif suggestion.category == "Technology":
            if 'suggested_technologies' not in st.session_state:
                st.session_state['suggested_technologies'] = []
            # Extract technology from suggestion text
            tech = suggestion.suggestion.replace("Consider '", "").replace("' in your technology stack", "")
            if tech not in st.session_state['suggested_technologies']:
                st.session_state['suggested_technologies'].append(tech)
    
    def _show_applied_suggestions(self) -> None:
        """Show applied suggestions summary."""
        if 'applied_suggestions' in st.session_state and st.session_state['applied_suggestions']:
            st.markdown("### 📋 Applied AI Suggestions")
            
            for i, suggestion in enumerate(st.session_state['applied_suggestions'][-5:], 1):  # Show last 5
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.write(f"**{i}. {suggestion['category']}:** {suggestion['suggestion']}")
                    with col2:
                        st.write(f"*Applied at {suggestion['applied_at']}*")
            
            if len(st.session_state['applied_suggestions']) > 5:
                st.write(f"*...and {len(st.session_state['applied_suggestions']) - 5} more suggestions*")
            
            # Clear suggestions button
            if st.button("🗑️ Clear Applied Suggestions", key="clear_suggestions"):
                st.session_state['applied_suggestions'] = []
                st.session_state.pop('suggested_pain_points', None)
                st.session_state.pop('suggested_job_titles', None)
                st.session_state.pop('suggested_technologies', None)
                st.rerun()
    
    def _analyze_existing_profile(self, profile_id: int) -> None:
        """Analyze an existing ICP profile with AI."""
        try:
            user = st.session_state.get('user')
            if not user:
                st.error("User not authenticated")
                return
            
            # Get profile data
            profile = icp_service.get_icp_profile(profile_id, user['id'])
            if not profile:
                st.error("Profile not found")
                return
            
            # Convert to dict for AI analysis
            profile_data = {
                "name": profile.name,
                "industry": profile.industry,
                "company_size_min": profile.company_size_min,
                "company_size_max": profile.company_size_max,
                "locations": profile.locations or [],
                "job_titles": profile.job_titles or [],
                "pain_points": profile.pain_points or [],
                "budget_range": profile.budget_range,
                "technology_stack": profile.technology_stack or []
            }
            
            with st.spinner("AI is analyzing your ICP profile..."):
                analysis = ai_icp_service.analyze_icp_profile(profile_data)
            
            # Display analysis
            st.markdown("### 🔍 AI Analysis Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if analysis.strengths:
                    st.success("**Strengths**")
                    for strength in analysis.strengths:
                        st.write(f"✅ {strength}")
                
                if analysis.weaknesses:
                    st.error("**Areas for Improvement**")
                    for weakness in analysis.weaknesses:
                        st.write(f"⚠️ {weakness}")
            
            with col2:
                if analysis.recommendations:
                    st.info("**Recommendations**")
                    for rec in analysis.recommendations:
                        st.write(f"💡 {rec}")
                
                if analysis.market_insights:
                    st.warning("**Market Insights**")
                    for insight in analysis.market_insights:
                        st.write(f"📊 {insight}")
            
            if analysis.competitive_advantages:
                st.markdown("**Competitive Advantages**")
                for advantage in analysis.competitive_advantages:
                    st.write(f"🚀 {advantage}")
                    
        except Exception as e:
            logger.error(f"Error analyzing profile: {e}")
            st.error(f"Error analyzing profile: {e}")
    
    def _render_ai_filtering_prompt(self, icp_data: Dict) -> None:
        """Render AI-generated filtering prompt for lead qualification."""
        st.markdown("---")
        st.subheader("🤖 AI-Generated Lead Filtering Prompt")
        st.markdown("Use this prompt to qualify leads and determine if they match your ICP profile.")
        
        # Generate the filtering prompt
        with st.spinner("Generating AI filtering prompt..."):
            try:
                filtering_prompt = ai_icp_service.generate_lead_filtering_prompt(icp_data)
                
                if filtering_prompt:
                    # Display the prompt directly (not in an expander to avoid nesting)
                    st.markdown("### 📝 AI Filtering Prompt")
                    st.markdown(filtering_prompt)
                    
                    # Add copy functionality
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.info("💡 **Tip:** Copy this prompt to use with your lead qualification process, AI tools, or share with your sales team.")
                    
                    with col2:
                        if st.button("📋 Copy to Clipboard", key="copy_filtering_prompt"):
                            st.code(filtering_prompt, language="markdown")
                            st.success("✅ Prompt copied! You can now paste it anywhere.")
                    
                    with col3:
                        if st.button("🔄 Regenerate Prompt", key="regenerate_filtering_prompt"):
                            st.rerun()
                    
                    # Show usage instructions in a separate section (not nested expander)
                    st.markdown("### 📖 How to Use This Prompt")
                    st.markdown("""
                    **This AI-generated filtering prompt can be used for:**
                    
                    1. **Manual Lead Qualification**: Share with your sales team as a checklist
                    2. **Automated Lead Scoring**: Use the criteria to build scoring algorithms
                    3. **AI Tool Integration**: Feed this prompt to AI tools for lead analysis
                    4. **CRM Configuration**: Set up lead qualification workflows
                    5. **Training Materials**: Use as a training guide for new team members
                    
                    **Best Practices:**
                    - Review and customize the prompt based on your specific needs
                    - Test the criteria with a sample of your existing leads
                    - Update the prompt as your ICP evolves
                    - Combine with data from your CRM for better accuracy
                    """)
                
                else:
                    st.warning("⚠️ Unable to generate filtering prompt. Please check your AI configuration.")
                    
            except Exception as e:
                logger.error(f"Error generating filtering prompt: {e}")
                st.error(f"Error generating filtering prompt: {e}")


def render_icp_builder_page():
    """Render the ICP Builder page."""
    wizard = ICPWizard()
    wizard.render_wizard()
