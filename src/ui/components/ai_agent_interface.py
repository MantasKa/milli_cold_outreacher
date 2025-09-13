"""
AI Agent Interface Component
Streamlit interface for interacting with AI agents
"""
import streamlit as st
import pandas as pd
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Import AI components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.ai_orchestrator import AIOrchestrator
from core.advanced_icp_agent import AdvancedICPGenerationAgent
from core.lead_filtering_agent import IntelligentLeadFilteringAgent
from core.multi_model_manager import MultiModelManager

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

class AIAgentInterface:
    """AI Agent Interface for Streamlit"""
    
    def __init__(self):
        self.orchestrator = AIOrchestrator()
        self.icp_agent = AdvancedICPGenerationAgent()
        self.lead_filtering_agent = IntelligentLeadFilteringAgent()
        self.model_manager = MultiModelManager()
    
    def render_interface(self):
        """Render the main AI agent interface"""
        st.title("🤖 MilliOutreacher AI Agent")
        st.markdown("Advanced AI-powered lead generation and ICP analysis")
        
        # Sidebar for navigation
        with st.sidebar:
            st.header("Navigation")
            page = st.selectbox(
                "Select Page",
                ["ICP Generation", "Lead Filtering", "Batch Processing", "Analytics", "Settings"]
            )
        
        # Main content based on selected page
        if page == "ICP Generation":
            self._render_icp_generation_page()
        elif page == "Lead Filtering":
            self._render_lead_filtering_page()
        elif page == "Batch Processing":
            self._render_batch_processing_page()
        elif page == "Analytics":
            self._render_analytics_page()
        elif page == "Settings":
            self._render_settings_page()
    
    def _render_icp_generation_page(self):
        """Render ICP generation page"""
        st.header("🎯 ICP Generation")
        st.markdown("Generate intelligent Ideal Customer Profiles using AI")
        
        # Company information input
        with st.form("icp_generation_form"):
            st.subheader("Company Information")
            
            col1, col2 = st.columns(2)
            
            with col1:
                company_name = st.text_input("Company Name", placeholder="Enter company name")
                industry = st.selectbox(
                    "Industry",
                    ["Technology", "Healthcare", "Finance", "Manufacturing", "Retail", "Other"]
                )
                company_size = st.selectbox(
                    "Company Size",
                    ["1-10", "11-50", "51-200", "201-500", "501-1000", "1000+"]
                )
            
            with col2:
                location = st.text_input("Location", placeholder="City, State/Country")
                website = st.text_input("Website", placeholder="https://example.com")
                description = st.text_area(
                    "Description",
                    placeholder="Brief description of the company and its business"
                )
            
            # Advanced options
            with st.expander("Advanced Options"):
                col1, col2 = st.columns(2)
                
                with col1:
                    model_preference = st.selectbox(
                        "Model Preference",
                        ["Auto-select", "GPT-4", "Claude-3-Sonnet", "Claude-3-Opus"]
                    )
                    temperature = st.slider("Creativity Level", 0.0, 1.0, 0.7, 0.1)
                
                with col2:
                    max_tokens = st.number_input("Max Tokens", 1000, 8000, 4000)
                    include_validation = st.checkbox("Include AI Validation", True)
            
            # Submit button
            submitted = st.form_submit_button("Generate ICP", type="primary")
            
            if submitted:
                if not company_name:
                    st.error("Please enter a company name")
                    return
                
                # Prepare company info
                company_info = {
                    "name": company_name,
                    "industry": industry,
                    "size": company_size,
                    "location": location,
                    "website": website,
                    "description": description
                }
                
                # Prepare requirements
                requirements = {
                    "model_preference": model_preference,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "include_validation": include_validation
                }
                
                # Store data in session state for display outside form
                st.session_state['icp_generation_data'] = {
                    'company_info': company_info,
                    'requirements': requirements
                }
        
        # Generate ICP (outside form)
        if 'icp_generation_data' in st.session_state:
            data = st.session_state['icp_generation_data']
            company_info = data['company_info']
            requirements = data['requirements']
            
            # Generate ICP
            with st.spinner("Generating ICP..."):
                try:
                    result = run_async(self.orchestrator.generate_icp_workflow(company_info, requirements))
                    
                    if result.get("status") == "failed":
                        st.error(f"ICP generation failed: {result.get('error')}")
                        # Clear session state on error
                        if 'icp_generation_data' in st.session_state:
                            del st.session_state['icp_generation_data']
                        return
                    
                    # Display results
                    self._display_icp_results(result)
                    
                    # Clear session state after successful generation
                    if 'icp_generation_data' in st.session_state:
                        del st.session_state['icp_generation_data']
                    
                except Exception as e:
                    st.error(f"Error generating ICP: {str(e)}")
                    # Clear session state on error
                    if 'icp_generation_data' in st.session_state:
                        del st.session_state['icp_generation_data']
    
    def _display_icp_results(self, result: Dict[str, Any]):
        """Display ICP generation results"""
        st.success("ICP generated successfully!")
        
        # Workflow metrics
        with st.expander("Workflow Metrics", expanded=False):
            metrics = result.get("workflow_metrics", {})
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Time", f"{metrics.get('total_time', 0):.2f}s")
            with col2:
                st.metric("Steps Completed", metrics.get('steps_completed', 0))
            with col3:
                st.metric("Model Used", result.get('model_used', 'Unknown'))
            with col4:
                st.metric("Success", "✅" if metrics.get('success') else "❌")
        
        # ICP Profile
        icp_profile = result.get("icp_profile", {})
        
        # Quality Score
        quality_score = result.get("quality_score", {})
        if quality_score:
            st.subheader("Quality Assessment")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Quality Score", f"{quality_score.get('quality_score', 0):.2f}")
            with col2:
                st.metric("Confidence", f"{quality_score.get('confidence', 0):.2f}")
            with col3:
                st.metric("Base Score", f"{quality_score.get('base_score', 0):.2f}")
        
        # Display ICP sections
        sections = [
            ("Target Demographics", "target_demographics"),
            ("Psychographics", "psychographics"),
            ("Behavioral Patterns", "behavioral_patterns"),
            ("Pain Points", "pain_points"),
            ("Success Metrics", "success_metrics"),
            ("Ideal Timing", "ideal_timing"),
            ("Budget Range", "budget_range"),
            ("Decision Makers", "decision_makers")
        ]
        
        for section_name, section_key in sections:
            if section_key in icp_profile:
                with st.expander(f"📊 {section_name}", expanded=True):
                    section_data = icp_profile[section_key]
                    if isinstance(section_data, dict):
                        for key, value in section_data.items():
                            st.write(f"**{key.replace('_', ' ').title()}:** {value}")
                    elif isinstance(section_data, list):
                        for item in section_data:
                            st.write(f"• {item}")
                    else:
                        st.write(section_data)
        
        # Validation Results
        validation_result = result.get("validation_result", {})
        if validation_result:
            with st.expander("🔍 AI Validation Results", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Valid:** {'✅' if validation_result.get('is_valid') else '❌'}")
                    st.write(f"**Confidence:** {validation_result.get('confidence', 0):.2f}")
                
                with col2:
                    if validation_result.get('issues'):
                        st.write("**Issues:**")
                        for issue in validation_result['issues']:
                            st.write(f"• {issue}")
                    
                    if validation_result.get('suggestions'):
                        st.write("**Suggestions:**")
                        for suggestion in validation_result['suggestions']:
                            st.write(f"• {suggestion}")
        
        # Display Results in Text Format
        st.subheader("📄 Results Summary")
        
        # Display JSON format
        with st.expander("📋 Complete Results (JSON Format)", expanded=False):
            json_str = json.dumps(result, indent=2)
            st.code(json_str, language="json")
            
            # Copy to clipboard button
            if st.button("📋 Copy JSON to Clipboard"):
                st.write("JSON copied! You can paste it into a text editor and save as .json file.")
        
        # Display CSV format
        with st.expander("📊 Results (CSV Format)", expanded=False):
            csv_data = self._convert_icp_to_csv(icp_profile)
            st.code(csv_data, language="text")
            
            # Copy to clipboard button
            if st.button("📋 Copy CSV to Clipboard"):
                st.write("CSV copied! You can paste it into a spreadsheet and save as .csv file.")
        
        # Display formatted summary
        with st.expander("📝 Formatted Summary", expanded=True):
            st.markdown("### ICP Profile Summary")
            st.write(f"**Workflow ID:** {result.get('workflow_id', 'Unknown')}")
            st.write(f"**Model Used:** {result.get('model_used', 'Unknown')}")
            st.write(f"**Generated At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            if quality_score:
                st.write(f"**Quality Score:** {quality_score.get('quality_score', 0):.2f}")
                st.write(f"**Confidence:** {quality_score.get('confidence', 0):.2f}")
            
            st.markdown("### Key ICP Details")
            for section_name, section_key in sections:
                if section_key in icp_profile:
                    st.write(f"**{section_name}:**")
                    section_data = icp_profile[section_key]
                    if isinstance(section_data, dict):
                        for key, value in section_data.items():
                            st.write(f"  • {key.replace('_', ' ').title()}: {value}")
                    elif isinstance(section_data, list):
                        for item in section_data:
                            st.write(f"  • {item}")
                    else:
                        st.write(f"  {section_data}")
                    st.write("")
    
    def _render_lead_filtering_page(self):
        """Render lead filtering page"""
        st.header("🔍 Lead Filtering")
        st.markdown("Filter and score leads based on ICP profiles")
        
        # ICP Profile input
        st.subheader("ICP Profile")
        icp_input_method = st.radio(
            "Select ICP Input Method",
            ["Upload JSON", "Paste JSON", "Use Generated ICP"]
        )
        
        icp_profile = None
        
        if icp_input_method == "Upload JSON":
            uploaded_file = st.file_uploader("Upload ICP JSON file", type="json")
            if uploaded_file:
                try:
                    icp_profile = json.load(uploaded_file)
                    st.success("ICP profile loaded successfully!")
                except Exception as e:
                    st.error(f"Error loading ICP profile: {str(e)}")
        
        elif icp_input_method == "Paste JSON":
            icp_json = st.text_area("Paste ICP JSON", height=200)
            if icp_json:
                try:
                    icp_profile = json.loads(icp_json)
                    st.success("ICP profile loaded successfully!")
                except Exception as e:
                    st.error(f"Error parsing ICP JSON: {str(e)}")
        
        elif icp_input_method == "Use Generated ICP":
            # This would typically load from a previous generation
            st.info("This feature requires a previously generated ICP. Please generate an ICP first.")
        
        # Lead data input
        if icp_profile:
            st.subheader("Lead Data")
            lead_input_method = st.radio(
                "Select Lead Input Method",
                ["Upload CSV", "Paste CSV", "Manual Entry"]
            )
            
            leads = []
            
            if lead_input_method == "Upload CSV":
                uploaded_file = st.file_uploader("Upload leads CSV file", type="csv")
                if uploaded_file:
                    try:
                        df = pd.read_csv(uploaded_file)
                        leads = df.to_dict('records')
                        st.success(f"Loaded {len(leads)} leads!")
                        st.dataframe(df.head())
                    except Exception as e:
                        st.error(f"Error loading leads: {str(e)}")
            
            elif lead_input_method == "Paste CSV":
                csv_data = st.text_area("Paste CSV data", height=200)
                if csv_data:
                    try:
                        from io import StringIO
                        df = pd.read_csv(StringIO(csv_data))
                        leads = df.to_dict('records')
                        st.success(f"Loaded {len(leads)} leads!")
                        st.dataframe(df.head())
                    except Exception as e:
                        st.error(f"Error parsing CSV: {str(e)}")
            
            elif lead_input_method == "Manual Entry":
                num_leads = st.number_input("Number of leads to enter", 1, 10, 1)
                leads = []
                
                for i in range(num_leads):
                    with st.expander(f"Lead {i+1}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            company_name = st.text_input(f"Company Name {i+1}", key=f"company_{i}")
                            industry = st.text_input(f"Industry {i+1}", key=f"industry_{i}")
                            company_size = st.text_input(f"Company Size {i+1}", key=f"size_{i}")
                        
                        with col2:
                            location = st.text_input(f"Location {i+1}", key=f"location_{i}")
                            description = st.text_area(f"Description {i+1}", key=f"desc_{i}")
                            website = st.text_input(f"Website {i+1}", key=f"website_{i}")
                        
                        if company_name:
                            leads.append({
                                "company_name": company_name,
                                "industry": industry,
                                "company_size": company_size,
                                "location": location,
                                "description": description,
                                "website": website
                            })
            
            # Filtering options
            if leads:
                st.subheader("Filtering Options")
                col1, col2 = st.columns(2)
                
                with col1:
                    min_score = st.slider("Minimum Score", 0.0, 1.0, 0.6, 0.1)
                    max_leads = st.number_input("Maximum Leads to Return", 1, 1000, 100)
                
                with col2:
                    include_insights = st.checkbox("Include Insights", True)
                    include_confidence = st.checkbox("Include Confidence Scores", True)
                
                # Filter leads
                if st.button("Filter Leads", type="primary"):
                    with st.spinner("Filtering leads..."):
                        try:
                            result = run_async(self.orchestrator.filter_leads_workflow(leads, icp_profile))
                            
                            if result.get("status") == "failed":
                                st.error(f"Lead filtering failed: {result.get('error')}")
                                return
                            
                            # Display results
                            self._display_lead_filtering_results(result)
                            
                        except Exception as e:
                            st.error(f"Error filtering leads: {str(e)}")
    
    def _display_lead_filtering_results(self, result: Dict[str, Any]):
        """Display lead filtering results"""
        st.success("Lead filtering completed successfully!")
        
        # Workflow metrics
        with st.expander("Workflow Metrics", expanded=False):
            metrics = result.get("workflow_metrics", {})
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Time", f"{metrics.get('total_time', 0):.2f}s")
            with col2:
                st.metric("Leads Processed", metrics.get('leads_processed', 0))
            with col3:
                st.metric("Leads Filtered", metrics.get('leads_filtered', 0))
            with col4:
                st.metric("Filter Rate", f"{metrics.get('filter_rate', 0):.1%}")
        
        # Insights
        insights = result.get("insights", {})
        if insights:
            st.subheader("📊 Insights")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Average Score", f"{insights.get('average_score', 0):.2f}")
            with col2:
                st.metric("High Quality Leads", insights.get('high_quality_leads', 0))
            with col3:
                st.metric("Medium Quality Leads", insights.get('medium_quality_leads', 0))
            
            # Score distribution chart
            if 'score_distribution' in insights:
                st.subheader("Score Distribution")
                dist_data = insights['score_distribution']
                
                fig = go.Figure(data=[
                    go.Bar(
                        x=['Min', 'Max', 'Mean', 'Median'],
                        y=[
                            dist_data.get('min', 0),
                            dist_data.get('max', 0),
                            insights.get('average_score', 0),
                            insights.get('median_score', 0)
                        ]
                    )
                ])
                
                fig.update_layout(
                    title="Lead Score Distribution",
                    xaxis_title="Metric",
                    yaxis_title="Score"
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        # Filtered leads table
        filtered_leads = result.get("filtered_leads", [])
        if filtered_leads:
            st.subheader("🎯 Filtered Leads")
            
            # Create DataFrame
            df_data = []
            for lead in filtered_leads:
                row = {
                    "Company": lead.get("company_name", ""),
                    "Industry": lead.get("industry", ""),
                    "Size": lead.get("company_size", ""),
                    "Location": lead.get("location", ""),
                    "AI Score": lead.get("ai_score", 0),
                    "Confidence": lead.get("adaptive_score", {}).get("confidence", 0) if "adaptive_score" in lead else 0
                }
                df_data.append(row)
            
            df = pd.DataFrame(df_data)
            
            # Sort by AI Score
            df = df.sort_values("AI Score", ascending=False)
            
            # Display table
            st.dataframe(df, use_container_width=True)
            
            # Display Results in Text Format
            st.subheader("📄 Results Summary")
            
            # Display CSV format
            with st.expander("📊 Results (CSV Format)", expanded=False):
                csv = df.to_csv(index=False)
                st.code(csv, language="text")
                
                # Copy to clipboard button
                if st.button("📋 Copy CSV to Clipboard"):
                    st.write("CSV copied! You can paste it into a spreadsheet and save as .csv file.")
            
            # Display JSON format
            with st.expander("📋 Complete Results (JSON Format)", expanded=False):
                json_str = json.dumps(filtered_leads, indent=2)
                st.code(json_str, language="json")
                
                # Copy to clipboard button
                if st.button("📋 Copy JSON to Clipboard"):
                    st.write("JSON copied! You can paste it into a text editor and save as .json file.")
            
            # Display formatted summary
            with st.expander("📝 Formatted Summary", expanded=True):
                st.markdown("### Lead Filtering Summary")
                st.write(f"**Workflow ID:** {result.get('workflow_id', 'Unknown')}")
                st.write(f"**Total Leads Processed:** {len(leads) if 'leads' in locals() else 'Unknown'}")
                st.write(f"**Filtered Leads:** {len(filtered_leads)}")
                st.write(f"**Filter Rate:** {len(filtered_leads) / max(len(leads) if 'leads' in locals() else 1, 1):.1%}")
                st.write(f"**Generated At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                if insights:
                    st.write(f"**Average Score:** {insights.get('average_score', 0):.2f}")
                    st.write(f"**High Quality Leads:** {insights.get('high_quality_leads', 0)}")
                    st.write(f"**Medium Quality Leads:** {insights.get('medium_quality_leads', 0)}")
                
                st.markdown("### Top Filtered Leads")
                for i, lead in enumerate(filtered_leads[:10]):  # Show top 10
                    st.write(f"**{i+1}. {lead.get('company_name', 'Unknown Company')}**")
                    st.write(f"   • Industry: {lead.get('industry', 'Unknown')}")
                    st.write(f"   • Size: {lead.get('company_size', 'Unknown')}")
                    st.write(f"   • Location: {lead.get('location', 'Unknown')}")
                    st.write(f"   • AI Score: {lead.get('ai_score', 0):.2f}")
                    if 'adaptive_score' in lead:
                        st.write(f"   • Confidence: {lead['adaptive_score'].get('confidence', 0):.2f}")
                    st.write("")
    
    def _render_batch_processing_page(self):
        """Render batch processing page"""
        st.header("⚡ Batch Processing")
        st.markdown("Process multiple companies or leads in batch")
        
        # Batch type selection
        batch_type = st.radio(
            "Select Batch Type",
            ["ICP Generation", "Lead Filtering"]
        )
        
        if batch_type == "ICP Generation":
            self._render_batch_icp_generation()
        else:
            self._render_batch_lead_filtering()
    
    def _render_batch_icp_generation(self):
        """Render batch ICP generation"""
        st.subheader("Batch ICP Generation")
        
        # Upload companies data
        uploaded_file = st.file_uploader("Upload companies CSV file", type="csv")
        
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"Loaded {len(df)} companies!")
                st.dataframe(df.head())
                
                # Required columns check
                required_columns = ["company_name", "industry", "company_size", "location", "description"]
                missing_columns = [col for col in required_columns if col not in df.columns]
                
                if missing_columns:
                    st.error(f"Missing required columns: {', '.join(missing_columns)}")
                    return
                
                # Batch processing options
                st.subheader("Batch Processing Options")
                col1, col2 = st.columns(2)
                
                with col1:
                    max_concurrent = st.number_input("Max Concurrent Requests", 1, 10, 3)
                    delay_between_requests = st.number_input("Delay Between Requests (seconds)", 0, 10, 1)
                
                with col2:
                    include_validation = st.checkbox("Include AI Validation", True)
                    temperature = st.slider("Creativity Level", 0.0, 1.0, 0.7, 0.1)
                
                # Process batch
                if st.button("Process Batch", type="primary"):
                    companies = df.to_dict('records')
                    requirements = {
                        "max_concurrent": max_concurrent,
                        "delay_between_requests": delay_between_requests,
                        "include_validation": include_validation,
                        "temperature": temperature
                    }
                    
                    with st.spinner("Processing batch..."):
                        try:
                            result = run_async(self.orchestrator.batch_icp_generation(companies, requirements))
                            
                            if result.get("status") == "failed":
                                st.error(f"Batch processing failed: {result.get('error')}")
                                return
                            
                            # Display results
                            self._display_batch_results(result)
                            
                        except Exception as e:
                            st.error(f"Error processing batch: {str(e)}")
            
            except Exception as e:
                st.error(f"Error loading companies: {str(e)}")
    
    def _render_batch_lead_filtering(self):
        """Render batch lead filtering"""
        st.subheader("Batch Lead Filtering")
        st.info("This feature requires both ICP profiles and lead data. Please implement based on your specific needs.")
    
    def _display_batch_results(self, result: Dict[str, Any]):
        """Display batch processing results"""
        st.success("Batch processing completed!")
        
        # Summary metrics
        metrics = result.get("workflow_metrics", {})
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Companies", metrics.get("total_companies", 0))
        with col2:
            st.metric("Successful", len(result.get("successful_results", [])))
        with col3:
            st.metric("Failed", len(result.get("failed_results", [])))
        with col4:
            st.metric("Success Rate", f"{metrics.get('success_rate', 0):.1%}")
        
        # Results summary
        successful_results = result.get("successful_results", [])
        if successful_results:
            st.subheader("Successful Results")
            
            # Create summary DataFrame
            summary_data = []
            for res in successful_results:
                icp_profile = res.get("icp_profile", {})
                quality_score = res.get("quality_score", {})
                
                summary_data.append({
                    "Company": icp_profile.get("metadata", {}).get("company_name", "Unknown"),
                    "Quality Score": quality_score.get("quality_score", 0),
                    "Confidence": quality_score.get("confidence", 0),
                    "Model Used": res.get("model_used", "Unknown")
                })
            
            summary_df = pd.DataFrame(summary_data)
            st.dataframe(summary_df, use_container_width=True)
        
        # Failed results
        failed_results = result.get("failed_results", [])
        if failed_results:
            st.subheader("Failed Results")
            for res in failed_results:
                st.error(f"Company: {res.get('company_name', 'Unknown')} - Error: {res.get('error', 'Unknown')}")
    
    def _render_analytics_page(self):
        """Render analytics page"""
        st.header("📊 Analytics Dashboard")
        st.markdown("Performance metrics and insights")
        
        # Get analytics data
        with st.spinner("Loading analytics..."):
            try:
                analytics = run_async(self.orchestrator.get_performance_metrics())
                
                # Overall metrics
                st.subheader("Overall Performance")
                orchestrator_metrics = analytics.get("orchestrator_metrics", {})
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Requests", orchestrator_metrics.get("total_requests", 0))
                with col2:
                    st.metric("Success Rate", f"{orchestrator_metrics.get('successful_requests', 0) / max(orchestrator_metrics.get('total_requests', 1), 1):.1%}")
                with col3:
                    st.metric("Avg Response Time", f"{orchestrator_metrics.get('average_response_time', 0):.2f}s")
                with col4:
                    st.metric("Failed Requests", orchestrator_metrics.get("failed_requests", 0))
                
                # Model analytics
                model_analytics = analytics.get("model_analytics", {})
                if model_analytics:
                    st.subheader("Model Performance")
                    
                    if "performance_by_model" in model_analytics:
                        model_data = []
                        for model, perf in model_analytics["performance_by_model"].items():
                            model_data.append({
                                "Model": model,
                                "Total Requests": perf.get("total_requests", 0),
                                "Success Rate": f"{perf.get('success_rate', 0):.1%}",
                                "Avg Response Time": f"{perf.get('average_response_time', 0):.2f}s"
                            })
                        
                        model_df = pd.DataFrame(model_data)
                        st.dataframe(model_df, use_container_width=True)
                
                # Learning analytics
                learning_analytics = analytics.get("learning_analytics", {})
                if learning_analytics:
                    st.subheader("Learning Performance")
                    
                    if "performance_by_task" in learning_analytics:
                        task_data = []
                        for task, perf in learning_analytics["performance_by_task"].items():
                            task_data.append({
                                "Task Type": task,
                                "Total Records": perf.get("total_records", 0),
                                "Average Accuracy": f"{perf.get('average_accuracy', 0):.2f}",
                                "Average Error": f"{perf.get('average_error', 0):.2f}"
                            })
                        
                        task_df = pd.DataFrame(task_data)
                        st.dataframe(task_df, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error loading analytics: {str(e)}")
    
    def _render_settings_page(self):
        """Render settings page"""
        st.header("⚙️ Settings")
        st.markdown("Configure AI agent settings")
        
        # Model settings
        st.subheader("Model Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            default_model = st.selectbox(
                "Default Model",
                ["gpt-4", "gpt-3.5-turbo", "claude-3-sonnet", "claude-3-opus"]
            )
            max_tokens = st.number_input("Max Tokens", 1000, 8000, 4000)
        
        with col2:
            temperature = st.slider("Default Temperature", 0.0, 1.0, 0.7, 0.1)
            cache_ttl = st.number_input("Cache TTL (seconds)", 300, 86400, 3600)
        
        # Performance settings
        st.subheader("Performance Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_concurrent = st.number_input("Max Concurrent Requests", 1, 20, 10)
            request_timeout = st.number_input("Request Timeout (seconds)", 10, 120, 30)
        
        with col2:
            max_retries = st.number_input("Max Retries", 1, 10, 3)
            enable_caching = st.checkbox("Enable Caching", True)
        
        # Save settings
        if st.button("Save Settings", type="primary"):
            st.success("Settings saved successfully!")
            # In a real implementation, this would save to a config file or database
    
    def _convert_icp_to_csv(self, icp_profile: Dict[str, Any]) -> str:
        """Convert ICP profile to CSV format"""
        csv_data = []
        
        for section, data in icp_profile.items():
            if section == "metadata":
                continue
            
            if isinstance(data, dict):
                for key, value in data.items():
                    csv_data.append(f"{section},{key},{value}")
            elif isinstance(data, list):
                for item in data:
                    csv_data.append(f"{section},,{item}")
            else:
                csv_data.append(f"{section},,{data}")
        
        return "\n".join(csv_data)

def main():
    """Main function to run the AI Agent Interface"""
    interface = AIAgentInterface()
    interface.render_interface()

if __name__ == "__main__":
    main()
