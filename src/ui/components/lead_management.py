"""Lead Management components for Streamlit UI."""

import streamlit as st
import pandas as pd
import io
from typing import Dict, List, Optional
from datetime import datetime
import csv

from src.data.database import db_manager
from src.data.models import Lead, User
from src.utils.logging_config import get_logger
from src.core.icp_service import icp_service

logger = get_logger(__name__)


class LeadManagement:
    """Lead Management component for handling leads."""
    
    def __init__(self):
        self.required_columns = ['first_name', 'last_name', 'email', 'company_name']
        self.optional_columns = ['phone', 'linkedin_url', 'company_domain', 'company_size', 
                                'industry', 'location', 'job_title']
    
    def render_lead_management(self) -> None:
        """Render the complete Lead Management interface."""
        st.header("👥 Lead Management")
        st.markdown("Import, view, and manage your lead database.")
        
        # Create tabs for different functions
        tab1, tab2, tab3, tab4 = st.tabs(["📥 Import Leads", "👀 View Leads", "⚙️ Lead Operations", "🎯 Score Leads"])
        
        with tab1:
            self._render_import_tab()
        
        with tab2:
            self._render_view_tab()
        
        with tab3:
            self._render_operations_tab()
        
        with tab4:
            self._render_scoring_tab()
    
    def _render_import_tab(self) -> None:
        """Render the lead import tab."""
        st.subheader("Import Leads from CSV")
        
        # Show sample CSV format
        with st.expander("📋 Sample CSV Format", expanded=False):
            sample_data = {
                'first_name': ['John', 'Jane', 'Mike'],
                'last_name': ['Doe', 'Smith', 'Johnson'],
                'email': ['john@company.com', 'jane@company.com', 'mike@company.com'],
                'company_name': ['Acme Corp', 'Tech Inc', 'Startup LLC'],
                'phone': ['+1-555-0123', '+1-555-0124', '+1-555-0125'],
                'job_title': ['CEO', 'CTO', 'VP Sales'],
                'industry': ['Technology', 'Technology', 'SaaS'],
                'company_size': [50, 100, 25]
            }
            sample_df = pd.DataFrame(sample_data)
            st.dataframe(sample_df, use_container_width=True)
            st.info("💡 **Required columns:** first_name, last_name, email, company_name")
            st.info("💡 **Optional columns:** phone, linkedin_url, company_domain, company_size, industry, location, job_title")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type="csv",
            help="Upload a CSV file with your leads data"
        )
        
        if uploaded_file is not None:
            try:
                # Read CSV
                df = pd.read_csv(uploaded_file)
                
                # Validate columns
                missing_required = [col for col in self.required_columns if col not in df.columns]
                if missing_required:
                    st.error(f"❌ **Missing required columns:** {', '.join(missing_required)}")
                    st.info("Please ensure your CSV has the required columns and try again.")
                    return
                
                # Show preview
                st.subheader("📊 Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                st.info(f"📈 **Total rows:** {len(df)}")
                
                # Import options
                col1, col2 = st.columns(2)
                with col1:
                    assign_icp = st.checkbox("Assign to ICP Profile", value=False)
                with col2:
                    if assign_icp:
                        icp_profiles = self._get_icp_profiles()
                        if icp_profiles:
                            selected_icp = st.selectbox(
                                "Select ICP Profile",
                                options=[(p.id, p.name) for p in icp_profiles],
                                format_func=lambda x: x[1]
                            )
                        else:
                            st.warning("No ICP profiles found. Create one first.")
                            assign_icp = False
                
                # Import button
                if st.button("📥 Import Leads", type="primary"):
                    if assign_icp and not icp_profiles:
                        st.error("Please create an ICP profile first or uncheck the assignment option.")
                    else:
                        self._import_leads(df, selected_icp[0] if assign_icp else None)
                
            except Exception as e:
                st.error(f"❌ **Error reading CSV file:** {str(e)}")
                logger.error(f"Error reading CSV file: {e}")
    
    def _render_view_tab(self) -> None:
        """Render the lead viewing tab."""
        st.subheader("View Your Leads")
        
        # Get leads
        leads = self._get_user_leads()
        
        if not leads:
            st.info("📭 No leads found. Import some leads to get started!")
            return
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "new", "contacted", "responded", "booked", "unqualified"]
            )
        
        with col2:
            search_term = st.text_input("Search (name, company, email)", placeholder="Type to search...")
        
        with col3:
            sort_by = st.selectbox(
                "Sort by",
                ["created_at", "company_name", "first_name", "icp_score", "lead_score"]
            )
        
        # Filter and sort leads
        filtered_leads = self._filter_leads(leads, status_filter, search_term, sort_by)
        
        # Display leads
        st.subheader(f"📊 Leads ({len(filtered_leads)} of {len(leads)})")
        
        if filtered_leads:
            # Convert to DataFrame for better display
            leads_data = []
            for lead in filtered_leads:
                leads_data.append({
                    'ID': lead.id,
                    'Name': f"{lead.first_name or ''} {lead.last_name or ''}".strip() or 'N/A',
                    'Email': lead.email or 'N/A',
                    'Company': lead.company_name or 'N/A',
                    'Title': lead.job_title or 'N/A',
                    'Industry': lead.industry or 'N/A',
                    'Status': lead.status.title(),
                    'ICP Score': f"{lead.icp_score:.1f}%" if lead.icp_score else 'N/A',
                    'Created': lead.created_at.strftime('%Y-%m-%d') if lead.created_at else 'N/A'
                })
            
            df = pd.DataFrame(leads_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No leads match your filters.")
    
    def _render_operations_tab(self) -> None:
        """Render the lead operations tab."""
        st.subheader("Lead Operations")
        
        # Get leads for operations
        leads = self._get_user_leads()
        
        if not leads:
            st.info("📭 No leads available for operations.")
            return
        
        # Lead selection
        lead_options = {f"{lead.first_name or ''} {lead.last_name or ''} ({lead.company_name or 'No Company'})": lead.id 
                       for lead in leads}
        
        selected_lead_name = st.selectbox(
            "Select Lead",
            options=list(lead_options.keys()),
            help="Choose a lead to perform operations on"
        )
        
        if selected_lead_name:
            lead_id = lead_options[selected_lead_name]
            lead = next((l for l in leads if l.id == lead_id), None)
            
            if lead:
                self._render_lead_operations(lead)
    
    def _render_lead_operations(self, lead: Lead) -> None:
        """Render operations for a specific lead."""
        st.subheader(f"Operations for {lead.first_name or ''} {lead.last_name or ''}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Lead Information**")
            st.write(f"**Email:** {lead.email or 'N/A'}")
            st.write(f"**Company:** {lead.company_name or 'N/A'}")
            st.write(f"**Title:** {lead.job_title or 'N/A'}")
            st.write(f"**Industry:** {lead.industry or 'N/A'}")
            st.write(f"**Status:** {lead.status.title()}")
            st.write(f"**ICP Score:** {lead.icp_score:.1f}%" if lead.icp_score else "**ICP Score:** N/A")
        
        with col2:
            st.write("**Operations**")
            
            # Update status
            new_status = st.selectbox(
                "Update Status",
                ["new", "contacted", "responded", "booked", "unqualified"],
                index=["new", "contacted", "responded", "booked", "unqualified"].index(lead.status)
            )
            
            if st.button("Update Status"):
                if self._update_lead_status(lead.id, new_status):
                    st.success(f"✅ Status updated to {new_status.title()}")
                    st.rerun()
                else:
                    st.error("❌ Failed to update status")
            
            # Add notes
            st.text_area("Notes", value=lead.notes or "", key=f"notes_{lead.id}")
            
            if st.button("Save Notes"):
                notes = st.session_state.get(f"notes_{lead.id}", "")
                if self._update_lead_notes(lead.id, notes):
                    st.success("✅ Notes saved")
                else:
                    st.error("❌ Failed to save notes")
            
            # Delete lead
            if st.button("🗑️ Delete Lead", type="secondary"):
                if st.session_state.get(f"confirm_delete_{lead.id}", False):
                    if self._delete_lead(lead.id):
                        st.success("✅ Lead deleted")
                        st.rerun()
                    else:
                        st.error("❌ Failed to delete lead")
                else:
                    st.session_state[f"confirm_delete_{lead.id}"] = True
                    st.warning("⚠️ Click Delete again to confirm")
    
    def _get_icp_profiles(self) -> List:
        """Get user's ICP profiles."""
        try:
            user = st.session_state.get('user')
            if not user:
                return []
            return icp_service.get_user_icp_profiles(user['id'])
        except Exception as e:
            logger.error(f"Error getting ICP profiles: {e}")
            return []
    
    def _get_user_leads(self) -> List[Lead]:
        """Get user's leads."""
        try:
            user = st.session_state.get('user')
            if not user:
                return []
            
            with db_manager.get_session() as session:
                leads = session.query(Lead).filter(
                    Lead.user_id == user['id']
                ).order_by(Lead.created_at.desc()).all()
                return leads
        except Exception as e:
            logger.error(f"Error getting user leads: {e}")
            return []
    
    def _filter_leads(self, leads: List[Lead], status_filter: str, search_term: str, sort_by: str) -> List[Lead]:
        """Filter and sort leads."""
        filtered = leads
        
        # Filter by status
        if status_filter != "All":
            filtered = [lead for lead in filtered if lead.status == status_filter]
        
        # Filter by search term
        if search_term:
            search_lower = search_term.lower()
            filtered = [lead for lead in filtered if 
                       (lead.first_name and search_lower in lead.first_name.lower()) or
                       (lead.last_name and search_lower in lead.last_name.lower()) or
                       (lead.email and search_lower in lead.email.lower()) or
                       (lead.company_name and search_lower in lead.company_name.lower())]
        
        # Sort
        if sort_by == "created_at":
            filtered.sort(key=lambda x: x.created_at or datetime.min, reverse=True)
        elif sort_by == "company_name":
            filtered.sort(key=lambda x: x.company_name or "")
        elif sort_by == "first_name":
            filtered.sort(key=lambda x: x.first_name or "")
        elif sort_by == "icp_score":
            filtered.sort(key=lambda x: x.icp_score or 0, reverse=True)
        elif sort_by == "lead_score":
            filtered.sort(key=lambda x: x.lead_score or 0, reverse=True)
        
        return filtered
    
    def _import_leads(self, df: pd.DataFrame, icp_profile_id: Optional[int] = None) -> None:
        """Import leads from DataFrame."""
        try:
            user = st.session_state.get('user')
            if not user:
                st.error("User not authenticated")
                return
            
            imported_count = 0
            error_count = 0
            error_details = []
            
            with db_manager.get_session() as session:
                for index, row in df.iterrows():
                    try:
                        # Helper function to safely get string values
                        def safe_str(value, default=None):
                            if pd.isna(value) or value == '':
                                return default
                            return str(value).strip() or default
                        
                        # Helper function to safely get int values
                        def safe_int(value, default=None):
                            if pd.isna(value) or value == '':
                                return default
                            try:
                                return int(float(str(value)))
                            except (ValueError, TypeError):
                                return default
                        
                        # Create lead with safe value extraction
                        lead = Lead(
                            user_id=user['id'],
                            icp_profile_id=icp_profile_id,
                            first_name=safe_str(row.get('first_name')),
                            last_name=safe_str(row.get('last_name')),
                            email=safe_str(row.get('email')),
                            phone=safe_str(row.get('phone')),
                            linkedin_url=safe_str(row.get('linkedin_url')),
                            company_name=safe_str(row.get('company_name')),
                            company_domain=safe_str(row.get('company_domain')),
                            company_size=safe_int(row.get('company_size')),
                            industry=safe_str(row.get('industry')),
                            location=safe_str(row.get('location')),
                            job_title=safe_str(row.get('job_title')),
                            status='new'
                        )
                        
                        # Validate required fields
                        if not lead.first_name or not lead.last_name or not lead.email or not lead.company_name:
                            error_msg = f"Row {index + 1}: Missing required fields"
                            error_details.append(error_msg)
                            error_count += 1
                            continue
                        
                        session.add(lead)
                        imported_count += 1
                        
                    except Exception as e:
                        error_msg = f"Row {index + 1}: {str(e)}"
                        logger.error(f"Error importing lead at row {index}: {e}")
                        error_details.append(error_msg)
                        error_count += 1
                        continue
                
                session.commit()
            
            # Show results
            if imported_count > 0:
                st.success(f"✅ **Successfully imported {imported_count} leads!**")
                
                # Auto-score leads if assigned to ICP profile
                if icp_profile_id:
                    st.info("📊 Leads have been assigned to the selected ICP profile. Scoring leads...")
                    
                    # Get the ICP profile for scoring
                    icp_profiles = self._get_icp_profiles()
                    icp_profile = next((p for p in icp_profiles if p.id == icp_profile_id), None)
                    
                    if icp_profile:
                        # Score the newly imported leads
                        self._auto_score_imported_leads(imported_count, icp_profile)
                    else:
                        st.warning("⚠️ Could not find ICP profile for scoring. Please score leads manually in the Score Leads tab.")
                
                if error_count > 0:
                    st.warning(f"⚠️ {error_count} leads had errors and were skipped.")
                    with st.expander("View Error Details", expanded=False):
                        for error in error_details[:10]:  # Show first 10 errors
                            st.write(f"• {error}")
                        if len(error_details) > 10:
                            st.write(f"... and {len(error_details) - 10} more errors")
            else:
                st.error("❌ No leads were imported. Please check your data format.")
                if error_details:
                    with st.expander("View Error Details", expanded=True):
                        for error in error_details[:10]:
                            st.write(f"• {error}")
                        if len(error_details) > 10:
                            st.write(f"... and {len(error_details) - 10} more errors")
                
        except Exception as e:
            logger.error(f"Error importing leads: {e}")
            st.error(f"❌ **Import failed:** {str(e)}")
            st.error("Please check your CSV format and try again.")
    
    def _auto_score_imported_leads(self, imported_count: int, icp_profile) -> None:
        """Auto-score newly imported leads."""
        try:
            # Get the most recent leads (assuming they're the ones just imported)
            user = st.session_state.get('user')
            if not user:
                return
            
            with db_manager.get_session() as session:
                # Get the most recent leads for this user
                recent_leads = session.query(Lead).filter(
                    Lead.user_id == user['id'],
                    Lead.icp_profile_id == icp_profile.id
                ).order_by(Lead.created_at.desc()).limit(imported_count).all()
                
                scored_count = 0
                for lead in recent_leads:
                    try:
                        # Calculate ICP score
                        icp_score = icp_service.calculate_lead_icp_score(lead, icp_profile)
                        lead.icp_score = icp_score
                        lead.updated_at = datetime.utcnow()
                        scored_count += 1
                    except Exception as e:
                        logger.error(f"Error auto-scoring lead {lead.id}: {e}")
                        continue
                
                session.commit()
                
                if scored_count > 0:
                    st.success(f"🎯 **Auto-scored {scored_count} leads!** Average score: {sum(l.icp_score for l in recent_leads if l.icp_score) / scored_count:.1f}%")
                else:
                    st.warning("⚠️ Could not auto-score leads. Please use the Score Leads tab.")
                    
        except Exception as e:
            logger.error(f"Error auto-scoring leads: {e}")
            st.warning("⚠️ Auto-scoring failed. Please use the Score Leads tab to score leads manually.")
    
    def _update_lead_status(self, lead_id: int, new_status: str) -> bool:
        """Update lead status."""
        try:
            with db_manager.get_session() as session:
                lead = session.query(Lead).filter(Lead.id == lead_id).first()
                if lead:
                    lead.status = new_status
                    lead.updated_at = datetime.utcnow()
                    session.commit()
                    return True
                return False
        except Exception as e:
            logger.error(f"Error updating lead status: {e}")
            return False
    
    def _update_lead_notes(self, lead_id: int, notes: str) -> bool:
        """Update lead notes."""
        try:
            with db_manager.get_session() as session:
                lead = session.query(Lead).filter(Lead.id == lead_id).first()
                if lead:
                    lead.notes = notes
                    lead.updated_at = datetime.utcnow()
                    session.commit()
                    return True
                return False
        except Exception as e:
            logger.error(f"Error updating lead notes: {e}")
            return False
    
    def _delete_lead(self, lead_id: int) -> bool:
        """Delete a lead."""
        try:
            with db_manager.get_session() as session:
                lead = session.query(Lead).filter(Lead.id == lead_id).first()
                if lead:
                    session.delete(lead)
                    session.commit()
                    return True
                return False
        except Exception as e:
            logger.error(f"Error deleting lead: {e}")
            return False
    
    def _render_scoring_tab(self) -> None:
        """Render the lead scoring tab."""
        st.subheader("Score Leads Against ICP Profiles")
        
        # Get user's ICP profiles
        icp_profiles = self._get_icp_profiles()
        
        if not icp_profiles:
            st.warning("⚠️ No ICP profiles found. Create an ICP profile first to score leads.")
            st.info("Go to the ICP Builder to create your first ICP profile.")
            return
        
        # Get user's leads
        leads = self._get_user_leads()
        
        if not leads:
            st.info("📭 No leads found. Import some leads first.")
            return
        
        st.info(f"📊 **Found {len(leads)} leads** and **{len(icp_profiles)} ICP profiles**")
        
        # ICP Profile selection
        st.subheader("Select ICP Profile for Scoring")
        
        icp_options = {f"{p.name} ({p.industry})": p.id for p in icp_profiles}
        selected_icp_name = st.selectbox(
            "Choose ICP Profile",
            options=list(icp_options.keys()),
            help="Select an ICP profile to score leads against"
        )
        
        if selected_icp_name:
            selected_icp_id = icp_options[selected_icp_name]
            selected_icp = next((p for p in icp_profiles if p.id == selected_icp_id), None)
            
            if selected_icp:
                # Show ICP profile details
                with st.expander("📋 ICP Profile Details", expanded=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Name:** {selected_icp.name}")
                        st.write(f"**Industry:** {selected_icp.industry}")
                        if selected_icp.company_size_min and selected_icp.company_size_max:
                            st.write(f"**Company Size:** {selected_icp.company_size_min}-{selected_icp.company_size_max} employees")
                    with col2:
                        st.write(f"**Locations:** {', '.join(selected_icp.locations or [])}")
                        st.write(f"**Job Titles:** {len(selected_icp.job_titles or [])} selected")
                        st.write(f"**Pain Points:** {len(selected_icp.pain_points or [])} identified")
                
                # Scoring options
                st.subheader("Scoring Options")
                
                col1, col2 = st.columns(2)
                with col1:
                    score_all = st.checkbox("Score All Leads", value=True, help="Score all leads against this ICP profile")
                with col2:
                    if not score_all:
                        score_unscored = st.checkbox("Score Only Unscored Leads", value=True, help="Only score leads that don't have an ICP score yet")
                
                # Score leads button
                if st.button("🎯 Score Leads", type="primary"):
                    self._score_leads_against_icp(leads, selected_icp, score_all, score_unscored)
                
                # Show current scoring status
                self._show_scoring_status(leads, selected_icp_id)
    
    def _score_leads_against_icp(self, leads: List[Lead], icp_profile, score_all: bool, score_unscored: bool) -> None:
        """Score leads against an ICP profile."""
        try:
            if not score_all and not score_unscored:
                st.warning("Please select at least one scoring option.")
                return
            
            # Filter leads to score
            leads_to_score = []
            if score_all:
                leads_to_score = leads
            elif score_unscored:
                leads_to_score = [lead for lead in leads if lead.icp_score is None or lead.icp_score == 0]
            
            if not leads_to_score:
                st.info("No leads to score based on your criteria.")
                return
            
            st.info(f"🎯 **Scoring {len(leads_to_score)} leads against ICP profile: {icp_profile.name}**")
            
            # Create progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            scored_count = 0
            error_count = 0
            
            with db_manager.get_session() as session:
                for i, lead in enumerate(leads_to_score):
                    try:
                        # Update progress
                        progress = (i + 1) / len(leads_to_score)
                        progress_bar.progress(progress)
                        status_text.text(f"Scoring lead {i + 1} of {len(leads_to_score)}: {lead.first_name} {lead.last_name}")
                        
                        # Calculate ICP score
                        icp_score = icp_service.calculate_lead_icp_score(lead, icp_profile)
                        
                        # Update lead
                        lead.icp_score = icp_score
                        lead.icp_profile_id = icp_profile.id
                        lead.updated_at = datetime.utcnow()
                        
                        scored_count += 1
                        
                    except Exception as e:
                        logger.error(f"Error scoring lead {lead.id}: {e}")
                        error_count += 1
                        continue
                
                session.commit()
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
            # Show results
            if scored_count > 0:
                st.success(f"✅ **Successfully scored {scored_count} leads!**")
                
                # Show score distribution
                self._show_score_distribution(leads_to_score, icp_profile)
                
                if error_count > 0:
                    st.warning(f"⚠️ {error_count} leads had errors during scoring.")
            else:
                st.error("❌ No leads were scored. Please check for errors.")
                
        except Exception as e:
            logger.error(f"Error scoring leads: {e}")
            st.error(f"❌ **Scoring failed:** {str(e)}")
    
    def _show_scoring_status(self, leads: List[Lead], icp_profile_id: int) -> None:
        """Show current scoring status for leads."""
        st.subheader("Current Scoring Status")
        
        # Count leads by scoring status
        total_leads = len(leads)
        scored_leads = [lead for lead in leads if lead.icp_score is not None and lead.icp_score > 0]
        unscored_leads = [lead for lead in leads if lead.icp_score is None or lead.icp_score == 0]
        assigned_to_icp = [lead for lead in leads if lead.icp_profile_id == icp_profile_id]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Leads", total_leads)
        with col2:
            st.metric("Scored Leads", len(scored_leads))
        with col3:
            st.metric("Unscored Leads", len(unscored_leads))
        with col4:
            st.metric("Assigned to ICP", len(assigned_to_icp))
        
        # Show score distribution if there are scored leads
        if scored_leads:
            self._show_score_distribution(scored_leads, None)
    
    def _show_score_distribution(self, leads: List[Lead], icp_profile) -> None:
        """Show score distribution for leads."""
        if not leads:
            return
        
        # Calculate score distribution
        scores = [lead.icp_score for lead in leads if lead.icp_score is not None]
        
        if not scores:
            return
        
        # Create score ranges
        high_scores = len([s for s in scores if s >= 80])
        medium_scores = len([s for s in scores if 50 <= s < 80])
        low_scores = len([s for s in scores if s < 50])
        
        st.subheader("Score Distribution")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("High Scores (80%+)", high_scores, delta=f"{high_scores/len(scores)*100:.1f}%")
        with col2:
            st.metric("Medium Scores (50-79%)", medium_scores, delta=f"{medium_scores/len(scores)*100:.1f}%")
        with col3:
            st.metric("Low Scores (<50%)", low_scores, delta=f"{low_scores/len(scores)*100:.1f}%")
        
        # Show top scoring leads
        if scores:
            top_leads = sorted(leads, key=lambda x: x.icp_score or 0, reverse=True)[:5]
            
            st.subheader("Top Scoring Leads")
            for i, lead in enumerate(top_leads, 1):
                score = lead.icp_score or 0
                st.write(f"{i}. **{lead.first_name} {lead.last_name}** at {lead.company_name} - **{score:.1f}%**")


def render_lead_management_page():
    """Render the Lead Management page."""
    lead_mgmt = LeadManagement()
    lead_mgmt.render_lead_management()
