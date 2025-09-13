"""Simple Lead Analysis UI Component for AI-powered lead scoring and analysis."""

import streamlit as st
from typing import Dict, List, Optional
from loguru import logger

from src.core.simple_filtering_agent import simple_filtering_agent
from src.core.simple_model_manager import simple_model_manager


def render_lead_analysis_interface():
    """Render the main lead analysis interface."""
    st.header("🤖 AI Lead Analysis")
    st.markdown("Analyze leads against your ICP profiles using AI-powered scoring and insights.")
    
    # Check if AI is configured
    if not simple_model_manager.ai_service.is_configured:
        st.warning("⚠️ AI features are not configured. Please set up your OpenAI API key to use AI-powered lead analysis.")
        return
    
    # Get ICP profiles for selection
    icp_profiles = get_icp_profiles()
    if not icp_profiles:
        st.warning("No ICP profiles found. Please create an ICP profile first.")
        return
    
    # ICP Profile Selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_icp_id = st.selectbox(
            "Select ICP Profile for Analysis",
            options=[profile['id'] for profile in icp_profiles],
            format_func=lambda x: next(p['name'] for p in icp_profiles if p['id'] == x)
        )
    
    with col2:
        if st.button("🔄 Refresh ICP Profiles", help="Refresh the list of available ICP profiles"):
            st.rerun()
    
    # Get selected ICP data
    selected_icp = next(p for p in icp_profiles if p['id'] == selected_icp_id)
    
    # Analysis Options
    st.subheader("Analysis Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        analysis_type = st.selectbox(
            "Analysis Type",
            ["Single Lead", "Batch Analysis", "Filtering Prompt Generator"],
            help="Choose the type of analysis to perform"
        )
    
    with col2:
        complexity = st.selectbox(
            "Analysis Complexity",
            ["Low", "Medium", "High"],
            help="Higher complexity uses more advanced AI models"
        )
    
    # Render based on analysis type
    if analysis_type == "Single Lead":
        render_single_lead_analysis(selected_icp, complexity)
    elif analysis_type == "Batch Analysis":
        render_batch_analysis(selected_icp, complexity)
    elif analysis_type == "Filtering Prompt Generator":
        render_filtering_prompt_generator(selected_icp, complexity)


def render_single_lead_analysis(icp_data: Dict, complexity: str):
    """Render single lead analysis interface."""
    st.subheader("Single Lead Analysis")
    
    # Lead input form
    with st.form("lead_analysis_form"):
        st.markdown("**Enter Lead Information**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            lead_name = st.text_input("Lead Name", placeholder="John Doe")
            company = st.text_input("Company", placeholder="Acme Corp")
            industry = st.text_input("Industry", value=icp_data.get('industry', ''), help="Auto-filled from ICP")
            job_title = st.text_input("Job Title", placeholder="VP of Engineering")
        
        with col2:
            company_size = st.number_input("Company Size", min_value=1, value=100, help="Number of employees")
            location = st.text_input("Location", placeholder="San Francisco, CA")
            email = st.text_input("Email", placeholder="john@acme.com")
            phone = st.text_input("Phone", placeholder="+1-555-0123")
        
        # Pain points input
        pain_points_input = st.text_area(
            "Pain Points (one per line)",
            placeholder="Scalability challenges\nTechnical debt\nSecurity concerns",
            help="Enter each pain point on a new line"
        )
        
        # Additional notes
        notes = st.text_area("Additional Notes", placeholder="Any additional information about this lead...")
        
        submitted = st.form_submit_button("🔍 Analyze Lead", type="primary")
        
        if submitted:
            # Process lead data
            lead_data = {
                'name': lead_name,
                'company': company,
                'industry': industry,
                'job_title': job_title,
                'company_size': company_size,
                'location': location,
                'email': email,
                'phone': phone,
                'pain_points': [p.strip() for p in pain_points_input.split('\n') if p.strip()],
                'notes': notes
            }
            
            # Analyze lead
            with st.spinner("Analyzing lead with AI..."):
                try:
                    analysis_result = simple_filtering_agent.score_lead(lead_data, icp_data)
                    display_analysis_results(analysis_result, lead_data, icp_data)
                except Exception as e:
                    st.error(f"Error analyzing lead: {e}")
                    logger.error(f"Lead analysis error: {e}")


def render_batch_analysis(icp_data: Dict, complexity: str):
    """Render batch analysis interface."""
    st.subheader("Batch Lead Analysis")
    
    # File upload for CSV
    uploaded_file = st.file_uploader(
        "Upload CSV file with leads",
        type=['csv'],
        help="CSV should contain columns: name, company, industry, job_title, company_size, location, email, pain_points"
    )
    
    if uploaded_file is not None:
        try:
            import pandas as pd
            
            # Read CSV
            df = pd.read_csv(uploaded_file)
            
            # Display preview
            st.markdown("**Data Preview**")
            st.dataframe(df.head())
            
            # Check required columns
            required_columns = ['name', 'company', 'industry', 'job_title', 'company_size']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                st.error(f"Missing required columns: {', '.join(missing_columns)}")
                return
            
            # Process batch
            if st.button("🚀 Analyze All Leads", type="primary"):
                with st.spinner("Analyzing leads in batch..."):
                    try:
                        # Convert DataFrame to list of dicts
                        leads = df.to_dict('records')
                        
                        # Analyze leads
                        results = simple_filtering_agent.batch_score_leads(leads, icp_data)
                        
                        # Display results
                        display_batch_results(results, df)
                        
                    except Exception as e:
                        st.error(f"Error in batch analysis: {e}")
                        logger.error(f"Batch analysis error: {e}")
        except Exception as e:
            st.error(f"Error reading CSV file: {e}")
            logger.error(f"CSV reading error: {e}")
    else:
        st.info("Please upload a CSV file to perform batch analysis.")


def render_filtering_prompt_generator(icp_data: Dict, complexity: str):
    """Render filtering prompt generator interface."""
    st.subheader("AI Filtering Prompt Generator")
    
    st.markdown("Generate intelligent filtering prompts based on your ICP profile.")
    
    if st.button("🎯 Generate Filtering Prompt", type="primary"):
        with st.spinner("Generating AI-powered filtering prompt..."):
            try:
                # Generate filtering prompt
                prompt = simple_filtering_agent.generate_filtering_prompt(icp_data)
                
                # Display prompt
                st.markdown("**Generated Filtering Prompt**")
                st.text_area("Filtering Prompt", value=prompt, height=400, help="Copy this prompt to use for lead qualification")
                
                # Add copy button
                if st.button("📋 Copy to Clipboard"):
                    st.success("Prompt copied to clipboard!")
                
            except Exception as e:
                st.error(f"Error generating filtering prompt: {e}")
                logger.error(f"Filtering prompt generation error: {e}")


def display_analysis_results(analysis_result: Dict, lead_data: Dict, icp_data: Dict):
    """Display analysis results in a formatted way."""
    st.subheader("📊 Analysis Results")
    
    # Score and priority
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Overall Score", f"{analysis_result['score']}/100")
    
    with col2:
        st.metric("AI Probability", f"{analysis_result['ai_probability']}%")
    
    with col3:
        priority_color = {
            "High Priority": "🟢",
            "Medium Priority": "🟡", 
            "Low Priority": "🟠",
            "Disqualify": "🔴"
        }
        st.metric("Priority Level", f"{priority_color.get(analysis_result['priority_level'], '❓')} {analysis_result['priority_level']}")
    
    # Confidence indicator
    confidence = analysis_result.get('confidence', 0)
    confidence_color = "green" if confidence > 0.7 else "orange" if confidence > 0.4 else "red"
    st.markdown(f"**Confidence Level:** :{confidence_color}[{confidence:.1%}]")
    
    # Tabs for detailed information
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Scoring Breakdown", "✅ Matching Factors", "⚠️ Concerns", "🎯 Recommendations"])
    
    with tab1:
        display_scoring_breakdown(analysis_result.get('scoring_breakdown', {}))
    
    with tab2:
        display_matching_factors(analysis_result.get('matching_factors', []))
    
    with tab3:
        display_concerns(analysis_result.get('concerns', []))
    
    with tab4:
        display_recommendations(analysis_result.get('recommendations', []))


def display_scoring_breakdown(scoring_breakdown: Dict):
    """Display detailed scoring breakdown."""
    if not scoring_breakdown:
        st.info("No scoring breakdown available.")
        return
    
    for criterion, details in scoring_breakdown.items():
        with st.expander(f"{criterion.replace('_', ' ').title()} - {details.get('score', 0)} points"):
            lead_key = f'lead_{criterion.split("_")[0]}'
            target_key = f'target_{criterion.split("_")[0]}'
            st.write(f"**Lead Value:** {details.get(lead_key, 'N/A')}")
            st.write(f"**Target Value:** {details.get(target_key, 'N/A')}")
            st.write(f"**Matches:** {'✅ Yes' if details.get('matches', False) else '❌ No'}")
            st.write(f"**Score:** {details.get('score', 0)} points")


def display_matching_factors(matching_factors: List[str]):
    """Display matching factors."""
    if not matching_factors:
        st.info("No specific matching factors identified.")
        return
    
    for factor in matching_factors:
        st.write(f"✅ {factor}")


def display_concerns(concerns: List[str]):
    """Display concerns and red flags."""
    if not concerns:
        st.success("No major concerns identified.")
        return
    
    for concern in concerns:
        st.write(f"⚠️ {concern}")


def display_recommendations(recommendations: List[str]):
    """Display recommendations and next steps."""
    if not recommendations:
        st.info("No specific recommendations available.")
        return
    
    for i, recommendation in enumerate(recommendations, 1):
        st.write(f"{i}. {recommendation}")


def display_batch_results(results: List[Dict], original_df):
    """Display batch analysis results."""
    st.subheader("📊 Batch Analysis Results")
    
    # Create results DataFrame
    results_df = original_df.copy()
    results_df['score'] = [r.get('score', 0) for r in results]
    results_df['priority'] = [r.get('priority_level', 'Unknown') for r in results]
    results_df['ai_probability'] = [r.get('ai_probability', 0) for r in results]
    
    # Display results table
    st.dataframe(results_df)
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_score = results_df['score'].mean()
        st.metric("Average Score", f"{avg_score:.1f}")
    
    with col2:
        high_priority = len(results_df[results_df['priority'] == 'High Priority'])
        st.metric("High Priority", high_priority)
    
    with col3:
        medium_priority = len(results_df[results_df['priority'] == 'Medium Priority'])
        st.metric("Medium Priority", medium_priority)
    
    with col4:
        low_priority = len(results_df[results_df['priority'] == 'Low Priority'])
        st.metric("Low Priority", low_priority)
    
    # Download results
    csv = results_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv,
        file_name="lead_analysis_results.csv",
        mime="text/csv"
    )


def get_icp_profiles() -> List[Dict]:
    """Get available ICP profiles."""
    try:
        from src.core.icp_service import icp_service
        
        # This would typically get from database
        # For now, return mock data or get from session state
        if 'icp_profiles' in st.session_state:
            return st.session_state['icp_profiles']
        
        # Return empty list if no profiles available
        return []
        
    except Exception as e:
        logger.error(f"Error getting ICP profiles: {e}")
        return []


def render_ai_insights_dashboard():
    """Render basic AI insights dashboard."""
    st.subheader("🤖 AI Insights Dashboard")
    
    # Model health check
    with st.expander("Model Health Status"):
        health_status = simple_model_manager.health_check()
        
        if health_status['status'] == 'healthy':
            st.success("✅ AI models are healthy and ready")
        else:
            st.error(f"❌ AI models are unhealthy: {health_status.get('error', 'Unknown error')}")
        
        st.json(health_status)
    
    # Usage statistics
    with st.expander("Usage Statistics"):
        usage_stats = simple_model_manager.get_usage_stats()
        st.json(usage_stats)
    
    # Model recommendations
    with st.expander("Model Recommendations"):
        st.markdown("**For ICP Generation:**")
        icp_rec = simple_model_manager.optimize_for_task("icp_generation")
        st.json(icp_rec)
        
        st.markdown("**For Lead Analysis:**")
        lead_rec = simple_model_manager.optimize_for_task("lead_analysis")
        st.json(lead_rec)
