"""
Lead Viewing Interface Component
Streamlit interface for viewing and managing discovered leads
"""
import streamlit as st
import pandas as pd
import json
import asyncio
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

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

class LeadViewingInterface:
    """Lead Viewing Interface for Streamlit"""
    
    def __init__(self):
        self.orchestrator = AIOrchestrator()
        self.api_base_url = "http://localhost:8000/api/ai"
    
    def render_interface(self):
        """Render the main lead viewing interface"""
        st.title("👥 Lead Discovery Results")
        st.markdown("View and manage your discovered leads from AI-powered search sessions")
        
        # Sidebar for navigation
        with st.sidebar:
            st.header("Navigation")
            page = st.selectbox(
                "Select Page",
                ["Discovery Sessions", "All Leads", "Lead Analytics", "Export Leads"]
            )
        
        # Main content based on selected page
        if page == "Discovery Sessions":
            self._render_discovery_sessions_page()
        elif page == "All Leads":
            self._render_all_leads_page()
        elif page == "Lead Analytics":
            self._render_lead_analytics_page()
        elif page == "Export Leads":
            self._render_export_leads_page()
    
    def _render_discovery_sessions_page(self):
        """Render discovery sessions page"""
        st.header("🔍 Discovery Sessions")
        st.markdown("View leads from specific discovery sessions")
        
        # Load discovery sessions
        sessions = self._load_discovery_sessions()
        
        if not sessions:
            st.warning("No discovery sessions found. Generate some leads first!")
            return
        
        # Display sessions in a table
        st.subheader("Recent Discovery Sessions")
        
        sessions_data = []
        for session in sessions:
            sessions_data.append({
                'Session ID': session.get('session_id', 'Unknown'),
                'ICP Profile ID': session.get('icp_profile_id', 'Unknown'),
                'Status': session.get('status', 'Unknown'),
                'Leads Found': session.get('leads_discovered', 0),
                'Leads Validated': session.get('leads_validated', 0),
                'Created': session.get('created_at', 'Unknown'),
                'Completed': session.get('completed_at', 'In Progress')
            })
        
        df_sessions = pd.DataFrame(sessions_data)
        st.dataframe(df_sessions, use_container_width=True)
        
        # Session selection
        st.subheader("View Session Details")
        session_options = {f"Session {s['session_id']} ({s['leads_discovered']} leads)": s for s in sessions}
        selected_session_name = st.selectbox(
            "Select a Discovery Session",
            options=list(session_options.keys()),
            key="session_selection"
        )
        
        if selected_session_name:
            selected_session = session_options[selected_session_name]
            self._render_session_details(selected_session)
    
    def _render_session_details(self, session: Dict[str, Any]):
        """Render detailed session information and leads"""
        st.subheader(f"Session Details: {session['session_id']}")
        
        # Session metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Status", session.get('status', 'Unknown'))
        
        with col2:
            st.metric("Leads Discovered", session.get('leads_discovered', 0))
        
        with col3:
            st.metric("Leads Validated", session.get('leads_validated', 0))
        
        with col4:
            validation_rate = (session.get('leads_validated', 0) / max(session.get('leads_discovered', 1), 1)) * 100
            st.metric("Validation Rate", f"{validation_rate:.1f}%")
        
        # Load and display leads for this session
        leads = self._load_session_leads(session['session_id'])
        
        if leads:
            st.subheader(f"Discovered Leads ({len(leads)} total)")
            
            # Lead filtering options
            col1, col2, col3 = st.columns(3)
            
            with col1:
                min_confidence = st.slider(
                    "Minimum Confidence Score",
                    0.0, 1.0, 0.0, 0.1,
                    key=f"min_confidence_{session['session_id']}"
                )
            
            with col2:
                industry_filter = st.selectbox(
                    "Filter by Industry",
                    ["All"] + list(set(lead.get('industry', 'Unknown') for lead in leads if lead.get('industry'))),
                    key=f"industry_filter_{session['session_id']}"
                )
            
            with col3:
                validation_filter = st.selectbox(
                    "Validation Status",
                    ["All", "Validated", "Not Validated"],
                    key=f"validation_filter_{session['session_id']}"
                )
            
            # Filter leads
            filtered_leads = self._filter_leads(leads, min_confidence, industry_filter, validation_filter)
            
            # Display leads table
            self._display_leads_table(filtered_leads, session['session_id'])
            
            # Download options
            self._render_download_options(filtered_leads, session['session_id'])
        else:
            st.warning("No leads found for this session.")
    
    def _render_all_leads_page(self):
        """Render all leads page"""
        st.header("📊 All Discovered Leads")
        st.markdown("View all leads from all discovery sessions")
        
        # Load all leads
        all_leads = self._load_all_leads()
        
        if not all_leads:
            st.warning("No leads found in the database.")
            return
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Leads", len(all_leads))
        
        with col2:
            validated_leads = sum(1 for lead in all_leads if lead.get('is_validated', False))
            st.metric("Validated Leads", validated_leads)
        
        with col3:
            avg_confidence = sum(lead.get('validation_score', 0) for lead in all_leads) / len(all_leads)
            st.metric("Avg Confidence", f"{avg_confidence:.2f}")
        
        with col4:
            unique_industries = len(set(lead.get('industry', 'Unknown') for lead in all_leads if lead.get('industry')))
            st.metric("Industries", unique_industries)
        
        # Filtering options
        st.subheader("Filter Leads")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            min_confidence = st.slider("Minimum Confidence", 0.0, 1.0, 0.0, 0.1)
        
        with col2:
            industry_filter = st.selectbox(
                "Industry",
                ["All"] + sorted(list(set(lead.get('industry', 'Unknown') for lead in all_leads if lead.get('industry'))))
            )
        
        with col3:
            validation_filter = st.selectbox(
                "Validation Status",
                ["All", "Validated", "Not Validated"]
            )
        
        with col4:
            source_filter = st.selectbox(
                "Source",
                ["All"] + sorted(list(set(lead.get('source', 'Unknown') for lead in all_leads if lead.get('source'))))
            )
        
        # Filter leads
        filtered_leads = self._filter_leads(all_leads, min_confidence, industry_filter, validation_filter, source_filter)
        
        st.subheader(f"Filtered Results ({len(filtered_leads)} leads)")
        
        # Display leads table
        self._display_leads_table(filtered_leads, "all_leads")
        
        # Download options
        self._render_download_options(filtered_leads, "all_leads")
    
    def _render_lead_analytics_page(self):
        """Render lead analytics page"""
        st.header("📈 Lead Analytics")
        st.markdown("Analyze your lead discovery performance and trends")
        
        # Load all leads for analytics
        all_leads = self._load_all_leads()
        
        if not all_leads:
            st.warning("No leads found for analytics.")
            return
        
        # Analytics tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "Overview", "Industry Analysis", "Quality Metrics", "Discovery Trends"
        ])
        
        with tab1:
            self._render_analytics_overview(all_leads)
        
        with tab2:
            self._render_industry_analysis(all_leads)
        
        with tab3:
            self._render_quality_metrics(all_leads)
        
        with tab4:
            self._render_discovery_trends(all_leads)
    
    def _render_analytics_overview(self, leads: List[Dict[str, Any]]):
        """Render analytics overview"""
        st.subheader("Lead Discovery Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_leads = len(leads)
            st.metric("Total Leads", f"{total_leads:,}")
        
        with col2:
            validated_leads = sum(1 for lead in leads if lead.get('is_validated', False))
            validation_rate = (validated_leads / max(total_leads, 1)) * 100
            st.metric("Validation Rate", f"{validation_rate:.1f}%")
        
        with col3:
            avg_confidence = sum(lead.get('validation_score', 0) for lead in leads) / max(total_leads, 1)
            st.metric("Avg Confidence", f"{avg_confidence:.2f}")
        
        with col4:
            high_confidence_leads = sum(1 for lead in leads if lead.get('validation_score', 0) >= 0.8)
            st.metric("High Confidence Leads", f"{high_confidence_leads:,}")
        
        # Lead distribution by source
        st.subheader("Leads by Source")
        source_counts = {}
        for lead in leads:
            source = lead.get('source', 'Unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        
        if source_counts:
            fig = px.pie(
                values=list(source_counts.values()),
                names=list(source_counts.keys()),
                title="Lead Distribution by Source"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_industry_analysis(self, leads: List[Dict[str, Any]]):
        """Render industry analysis"""
        st.subheader("Industry Analysis")
        
        # Industry distribution
        industry_counts = {}
        industry_confidence = {}
        
        for lead in leads:
            industry = lead.get('industry', 'Unknown')
            confidence = lead.get('validation_score', 0)
            
            industry_counts[industry] = industry_counts.get(industry, 0) + 1
            if industry not in industry_confidence:
                industry_confidence[industry] = []
            industry_confidence[industry].append(confidence)
        
        # Calculate average confidence per industry
        industry_avg_confidence = {
            industry: sum(confidences) / len(confidences)
            for industry, confidences in industry_confidence.items()
        }
        
        # Create industry analysis dataframe
        industry_data = []
        for industry, count in industry_counts.items():
            industry_data.append({
                'Industry': industry,
                'Lead Count': count,
                'Avg Confidence': industry_avg_confidence[industry],
                'High Confidence Leads': sum(1 for conf in industry_confidence[industry] if conf >= 0.8)
            })
        
        df_industry = pd.DataFrame(industry_data)
        df_industry = df_industry.sort_values('Lead Count', ascending=False)
        
        # Display industry table
        st.dataframe(df_industry, use_container_width=True)
        
        # Industry confidence chart
        fig = px.bar(
            df_industry.head(10),
            x='Industry',
            y='Avg Confidence',
            title='Average Confidence by Industry (Top 10)',
            color='Lead Count',
            color_continuous_scale='Viridis'
        )
        fig.update_xaxis(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_quality_metrics(self, leads: List[Dict[str, Any]]):
        """Render quality metrics"""
        st.subheader("Lead Quality Metrics")
        
        # Confidence score distribution
        confidence_scores = [lead.get('validation_score', 0) for lead in leads]
        
        if confidence_scores:
            fig = px.histogram(
                x=confidence_scores,
                nbins=20,
                title="Confidence Score Distribution",
                labels={'x': 'Confidence Score', 'y': 'Number of Leads'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Quality categories
        quality_categories = {
            'High Quality (≥0.8)': sum(1 for score in confidence_scores if score >= 0.8),
            'Medium Quality (0.5-0.8)': sum(1 for score in confidence_scores if 0.5 <= score < 0.8),
            'Low Quality (<0.5)': sum(1 for score in confidence_scores if score < 0.5)
        }
        
        fig = px.pie(
            values=list(quality_categories.values()),
            names=list(quality_categories.keys()),
            title="Lead Quality Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_discovery_trends(self, leads: List[Dict[str, Any]]):
        """Render discovery trends"""
        st.subheader("Discovery Trends Over Time")
        
        # Group leads by discovery date
        discovery_dates = {}
        for lead in leads:
            discovered_at = lead.get('discovered_at')
            if discovered_at:
                if isinstance(discovered_at, str):
                    date = discovered_at.split('T')[0]  # Extract date part
                else:
                    date = discovered_at.strftime('%Y-%m-%d')
                
                if date not in discovery_dates:
                    discovery_dates[date] = 0
                discovery_dates[date] += 1
        
        if discovery_dates:
            # Create trend data
            trend_data = []
            for date, count in sorted(discovery_dates.items()):
                trend_data.append({
                    'Date': date,
                    'Leads Discovered': count
                })
            
            df_trends = pd.DataFrame(trend_data)
            
            # Plot trends
            fig = px.line(
                df_trends,
                x='Date',
                y='Leads Discovered',
                title='Lead Discovery Trends Over Time'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No discovery date information available for trend analysis.")
    
    def _render_export_leads_page(self):
        """Render export leads page"""
        st.header("📤 Export Leads")
        st.markdown("Export your discovered leads in various formats")
        
        # Load all leads
        all_leads = self._load_all_leads()
        
        if not all_leads:
            st.warning("No leads found to export.")
            return
        
        # Export options
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Export Format")
            export_format = st.selectbox(
                "Select Export Format",
                ["CSV", "Excel", "JSON", "PDF Report"]
            )
        
        with col2:
            st.subheader("Filter Options")
            include_validated_only = st.checkbox("Include Validated Leads Only", value=False)
            min_confidence_export = st.slider("Minimum Confidence Score", 0.0, 1.0, 0.0, 0.1)
        
        # Filter leads for export
        export_leads = all_leads
        if include_validated_only:
            export_leads = [lead for lead in export_leads if lead.get('is_validated', False)]
        
        export_leads = [lead for lead in export_leads if lead.get('validation_score', 0) >= min_confidence_export]
        
        st.subheader(f"Export Preview ({len(export_leads)} leads)")
        
        if export_leads:
            # Display preview
            preview_data = []
            for lead in export_leads[:10]:  # Show first 10
                preview_data.append({
                    'Company': lead.get('company_name', 'Unknown'),
                    'Industry': lead.get('industry', 'Unknown'),
                    'Location': lead.get('location', 'Unknown'),
                    'Confidence': f"{lead.get('validation_score', 0):.2f}",
                    'Validated': 'Yes' if lead.get('is_validated', False) else 'No',
                    'Source': lead.get('source', 'Unknown')
                })
            
            df_preview = pd.DataFrame(preview_data)
            st.dataframe(df_preview, use_container_width=True)
            
            if len(export_leads) > 10:
                st.info(f"Showing first 10 of {len(export_leads)} leads. All leads will be included in export.")
            
            # Export buttons
            if export_format == "CSV":
                csv_data = self._prepare_csv_export(export_leads)
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name=f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            elif export_format == "Excel":
                excel_data = self._prepare_excel_export(export_leads)
                st.download_button(
                    label="Download Excel",
                    data=excel_data,
                    file_name=f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            
            elif export_format == "JSON":
                json_data = self._prepare_json_export(export_leads)
                st.download_button(
                    label="Download JSON",
                    data=json_data,
                    file_name=f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            elif export_format == "PDF Report":
                st.info("PDF export functionality would be implemented here.")
        else:
            st.warning("No leads match the selected criteria.")
    
    def _load_discovery_sessions(self) -> List[Dict[str, Any]]:
        """Load discovery sessions from API"""
        try:
            response = requests.get(f"{self.api_base_url}/leads/sessions")
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Failed to load discovery sessions: {response.status_code}")
                return []
        except Exception as e:
            st.error(f"Error loading discovery sessions: {str(e)}")
            return []
    
    def _load_session_leads(self, session_id: str) -> List[Dict[str, Any]]:
        """Load leads for a specific session"""
        try:
            response = requests.get(f"{self.api_base_url}/leads/sessions/{session_id}/leads")
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Failed to load session leads: {response.status_code}")
                return []
        except Exception as e:
            st.error(f"Error loading session leads: {str(e)}")
            return []
    
    def _load_all_leads(self) -> List[Dict[str, Any]]:
        """Load all leads from database"""
        try:
            # This would need to be implemented in the API
            # For now, we'll use the existing view_leads.py approach
            import sqlite3
            conn = sqlite3.connect('data/leads.db')
            
            query = """
            SELECT 
                id,
                first_name,
                last_name,
                email,
                company_name,
                industry,
                company_size,
                location,
                job_title,
                icp_score,
                engagement_score,
                lead_score,
                status,
                source,
                created_at
            FROM leads 
            ORDER BY created_at DESC
            """
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            # Convert to list of dictionaries
            leads = []
            for _, row in df.iterrows():
                lead = {
                    'id': row['id'],
                    'name': f"{row['first_name']} {row['last_name']}",
                    'email': row['email'],
                    'company_name': row['company_name'],
                    'industry': row['industry'],
                    'company_size': row['company_size'],
                    'location': row['location'],
                    'job_title': row['job_title'],
                    'validation_score': row.get('lead_score', 0) / 100,  # Convert to 0-1 scale
                    'is_validated': row['status'] == 'validated',
                    'source': row['source'],
                    'discovered_at': row['created_at']
                }
                leads.append(lead)
            
            return leads
            
        except Exception as e:
            st.error(f"Error loading all leads: {str(e)}")
            return []
    
    def _filter_leads(self, leads: List[Dict[str, Any]], min_confidence: float = 0.0, 
                     industry_filter: str = "All", validation_filter: str = "All", 
                     source_filter: str = "All") -> List[Dict[str, Any]]:
        """Filter leads based on criteria"""
        filtered = leads
        
        # Filter by confidence
        filtered = [lead for lead in filtered if lead.get('validation_score', 0) >= min_confidence]
        
        # Filter by industry
        if industry_filter != "All":
            filtered = [lead for lead in filtered if lead.get('industry') == industry_filter]
        
        # Filter by validation status
        if validation_filter == "Validated":
            filtered = [lead for lead in filtered if lead.get('is_validated', False)]
        elif validation_filter == "Not Validated":
            filtered = [lead for lead in filtered if not lead.get('is_validated', False)]
        
        # Filter by source
        if source_filter != "All":
            filtered = [lead for lead in filtered if lead.get('source') == source_filter]
        
        return filtered
    
    def _display_leads_table(self, leads: List[Dict[str, Any]], context: str):
        """Display leads in a table format"""
        if not leads:
            st.info("No leads match the current filters.")
            return
        
        # Prepare data for display
        table_data = []
        for lead in leads:
            table_data.append({
                'Company': lead.get('company_name', 'Unknown'),
                'Industry': lead.get('industry', 'Unknown'),
                'Location': lead.get('location', 'Unknown'),
                'Job Title': lead.get('job_title', 'Unknown'),
                'Email': lead.get('email', 'Unknown'),
                'Confidence': f"{lead.get('validation_score', 0):.2f}",
                'Validated': 'Yes' if lead.get('is_validated', False) else 'No',
                'Source': lead.get('source', 'Unknown'),
                'Discovered': lead.get('discovered_at', 'Unknown')
            })
        
        df = pd.DataFrame(table_data)
        
        # Sort by confidence score
        df = df.sort_values('Confidence', ascending=False)
        
        # Display table
        st.dataframe(df, use_container_width=True)
    
    def _render_download_options(self, leads: List[Dict[str, Any]], context: str):
        """Render download options for leads"""
        if not leads:
            return
        
        st.subheader("Download Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            csv_data = self._prepare_csv_export(leads)
            st.download_button(
                label="📄 Download CSV",
                data=csv_data,
                file_name=f"leads_{context}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            json_data = self._prepare_json_export(leads)
            st.download_button(
                label="📋 Download JSON",
                data=json_data,
                file_name=f"leads_{context}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col3:
            st.info("Excel export coming soon!")
    
    def _prepare_csv_export(self, leads: List[Dict[str, Any]]) -> str:
        """Prepare CSV export data"""
        export_data = []
        for lead in leads:
            export_data.append({
                'Company Name': lead.get('company_name', ''),
                'Industry': lead.get('industry', ''),
                'Location': lead.get('location', ''),
                'Job Title': lead.get('job_title', ''),
                'Email': lead.get('email', ''),
                'Confidence Score': lead.get('validation_score', 0),
                'Validated': lead.get('is_validated', False),
                'Source': lead.get('source', ''),
                'Discovered At': lead.get('discovered_at', '')
            })
        
        df = pd.DataFrame(export_data)
        return df.to_csv(index=False)
    
    def _prepare_json_export(self, leads: List[Dict[str, Any]]) -> str:
        """Prepare JSON export data"""
        return json.dumps(leads, indent=2, default=str)
    
    def _prepare_excel_export(self, leads: List[Dict[str, Any]]) -> bytes:
        """Prepare Excel export data"""
        # This would require openpyxl or xlsxwriter
        # For now, return CSV data
        return self._prepare_csv_export(leads).encode()

def main():
    """Main function to run the lead viewing interface"""
    interface = LeadViewingInterface()
    interface.render_interface()

if __name__ == "__main__":
    main()
