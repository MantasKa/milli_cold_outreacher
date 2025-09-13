"""Main Streamlit application for the AI Outreach Engine."""

import streamlit as st
import sys
import os
from pathlib import Path
from datetime import datetime

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings import get_settings
from src.data.database import init_database
from src.utils.logging_config import get_logger, log_info
from src.utils.auth import session_manager
from src.ui.components.icp_wizard import render_icp_builder_page
from src.ui.components.lead_management import render_lead_management_page
from src.ui.components.ai_lead_analysis import render_ai_lead_analysis_page
from src.ui.components.simple_lead_analysis import render_lead_analysis_interface, render_ai_insights_dashboard

# Configure Streamlit page
st.set_page_config(
    page_title="AI Outreach Engine",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize logger
logger = get_logger(__name__)

# Initialize database
try:
    init_database()
    log_info("Database initialized successfully")
except Exception as e:
    st.error(f"Failed to initialize database: {e}")
    st.stop()

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

def get_current_user():
    """Get current user from session state or session manager."""
    # Check if we're in bypass mode
    if st.session_state.get('authenticated') and 'user' in st.session_state:
        return st.session_state['user']
    else:
        user = session_manager.get_current_user()
        if user is None:
            # Fallback to default user if no user is found
            return {
                'id': 1,
                'email': 'mantas@startupwibes.com',
                'name': 'Mantas',
                'company': 'StarupWibes',
                'login_time': datetime.now()
            }
        return user

def main():
    """Main application function."""
    
    # TEMPORARY: Bypass authentication for testing
    # TODO: Remove this bypass before production deployment
    BYPASS_AUTH = True  # Set to False to enable authentication
    
    if BYPASS_AUTH:
        # Create a mock user session for testing
        st.session_state.authenticated = True
        st.session_state.user = {
            'id': 1,
            'email': 'mantas@startupwibes.com',
            'name': 'Mantas',
            'company': 'StarupWibes',
            'login_time': datetime.now()
        }
        show_main_app()
    else:
        # Check authentication
        if not session_manager.is_authenticated():
            show_login_page()
        else:
            show_main_app()

def show_login_page():
    """Display login/registration page."""
    
    st.title("🚀 AI Outreach Engine")
    st.markdown("**All-in-one outreach automation for SMBs**")
    st.markdown("Find the right leads, write the right message, send at the right time, and book calls automatically.")
    
    # Create tabs for login, registration, and password reset
    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Reset Password"])
    
    with tab1:
        st.header("Login to Your Account")
        
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="your@email.com")
            password = st.text_input("Password", type="password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if not email or not password:
                    st.error("Please fill in all fields")
                else:
                    if session_manager.login(email, password):
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password")
    
    with tab2:
        st.header("Create New Account")
        
        with st.form("register_form"):
            full_name = st.text_input("Full Name", placeholder="John Doe")
            email = st.text_input("Email", placeholder="your@email.com")
            company = st.text_input("Company", placeholder="Your Company")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submit_button = st.form_submit_button("Create Account")
            
            if submit_button:
                if not all([full_name, email, company, password, confirm_password]):
                    st.error("Please fill in all fields")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                elif len(password) < 8:
                    st.error("Password must be at least 8 characters long")
                else:
                    user = session_manager.auth_manager.create_user(
                        email=email,
                        password=password,
                        full_name=full_name,
                        company=company
                    )
                    
                    if user:
                        st.success("Account created successfully! Please login.")
                        st.rerun()
                    else:
                        st.error("Failed to create account. Email may already exist.")
    
    with tab3:
        st.header("Reset Your Password")
        
        # Check if we're in password reset mode
        if 'reset_mode' not in st.session_state:
            st.session_state.reset_mode = 'request'  # 'request' or 'reset'
        
        if st.session_state.reset_mode == 'request':
            st.write("Enter your email address to receive a password reset link.")
            
            with st.form("password_reset_request_form"):
                email = st.text_input("Email", placeholder="your@email.com")
                submit_button = st.form_submit_button("Send Reset Link")
                
                if submit_button:
                    if not email:
                        st.error("Please enter your email address")
                    else:
                        token = session_manager.auth_manager.generate_password_reset_token(email)
                        if token:
                            st.success("Password reset token generated! Check your email for instructions.")
                            st.info(f"**For demo purposes, your reset token is:** `{token}`")
                            st.info("In a real application, this would be sent via email.")
                            st.session_state.reset_email = email
                            st.session_state.reset_mode = 'reset'
                            st.rerun()
                        else:
                            st.error("Email not found or account is inactive")
        
        elif st.session_state.reset_mode == 'reset':
            st.write(f"Reset password for: {st.session_state.get('reset_email', '')}")
            
            with st.form("password_reset_form"):
                token = st.text_input("Reset Token", placeholder="Enter the token from your email")
                new_password = st.text_input("New Password", type="password")
                confirm_password = st.text_input("Confirm New Password", type="password")
                submit_button = st.form_submit_button("Reset Password")
                
                if submit_button:
                    if not all([token, new_password, confirm_password]):
                        st.error("Please fill in all fields")
                    elif new_password != confirm_password:
                        st.error("Passwords do not match")
                    elif len(new_password) < 8:
                        st.error("Password must be at least 8 characters long")
                    else:
                        email = st.session_state.get('reset_email')
                        if session_manager.auth_manager.reset_password(email, token, new_password):
                            st.success("Password reset successfully! Please login with your new password.")
                            # Reset the form state
                            if 'reset_mode' in st.session_state:
                                del st.session_state['reset_mode']
                            if 'reset_email' in st.session_state:
                                del st.session_state['reset_email']
                            st.rerun()
                        else:
                            st.error("Invalid or expired token. Please request a new reset link.")
            
            if st.button("Back to Request Reset"):
                if 'reset_mode' in st.session_state:
                    del st.session_state['reset_mode']
                if 'reset_email' in st.session_state:
                    del st.session_state['reset_email']
                st.rerun()

def show_main_app():
    """Display main application interface."""
    
    # Sidebar
    with st.sidebar:
        st.title("AI Outreach Engine")
        
        # Show bypass warning
        if st.session_state.get('authenticated') and 'user' in st.session_state:
            st.warning("🔓 **TESTING MODE** - Authentication bypassed")
        
        # User info
        user = get_current_user()
        if user:
            st.write(f"Welcome, {user['name'] or user['email']}!")
            st.write(f"Company: {user['company'] or 'Not specified'}")
        
        st.divider()
        
        # Navigation
        page = st.selectbox(
            "Navigate",
            ["Dashboard", "ICP Builder", "Lead Management", "AI Lead Analysis", "AI Agent Interface"]
        )
        
        st.divider()
        
        # Logout button
        if st.button("Logout", type="secondary"):
            session_manager.logout()
            st.rerun()
    
    # Main content area
    if page == "Dashboard":
        show_dashboard()
    elif page == "ICP Builder":
        show_icp_builder()
    elif page == "Lead Management":
        show_lead_management()
    elif page == "AI Lead Analysis":
        show_ai_lead_analysis()
    elif page == "AI Agent Interface":
        show_ai_agent_interface()

def show_dashboard():
    """Display dashboard page."""
    st.header("📊 Dashboard")
    
    # Show AI configuration status
    from src.core.ai_icp_service import ai_icp_service
    if not ai_icp_service.is_configured:
        st.warning("🤖 **AI Features Not Configured** - Get AI-powered suggestions and analysis by setting up your OpenAI API key in the .env file")
    else:
        st.success("🤖 **AI Features Active** - All AI-powered features are available")
    
    # Welcome message
    user = get_current_user()
    st.write(f"Welcome back, {user['name'] or user['email']}! Here's your outreach overview.")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Leads", "0", "0")
    
    with col2:
        st.metric("Active Campaigns", "0", "0")
    
    with col3:
        st.metric("Emails Sent", "0", "0")
    
    with col4:
        st.metric("Meetings Booked", "0", "0")
    
    st.divider()
    
    # Quick actions
    st.subheader("Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎯 Build ICP Profile", use_container_width=True):
            st.info("Navigate to ICP Builder to create your ideal customer profile")
    
    with col2:
        if st.button("📥 Import Leads", use_container_width=True):
            st.info("Navigate to Lead Management to import your lead list")
    
    with col3:
        if st.button("🚀 Start Campaign", use_container_width=True):
            st.info("Navigate to Campaigns to create your first outreach campaign")
    
    # Recent activity
    st.subheader("Recent Activity")
    st.info("No recent activity. Start by building your ICP profile and importing leads!")

def show_icp_builder():
    """Display ICP builder page."""
    render_icp_builder_page()

def show_lead_management():
    """Display lead management page."""
    render_lead_management_page()

def show_ai_lead_analysis():
    """Display AI lead analysis page."""
    render_ai_lead_analysis_page()

def show_ai_agent_interface():
    """Display AI Agent Interface page."""
    st.header("🤖 AI Agent Interface")
    st.markdown("Simplified AI-powered tools for ICP generation and lead analysis.")
    
    # Create tabs for different AI features
    tab1, tab2, tab3 = st.tabs(["🔍 Lead Analysis", "📊 AI Insights", "⚙️ Settings"])
    
    with tab1:
        render_lead_analysis_interface()
    
    with tab2:
        render_ai_insights_dashboard()
    
    with tab3:
        st.subheader("AI Agent Settings")
        st.info("AI agent settings and configuration will be available here.")
        
        # Show current AI configuration status
        from src.core.simple_model_manager import simple_model_manager
        
        health_status = simple_model_manager.health_check()
        
        if health_status['status'] == 'healthy':
            st.success("✅ AI agents are healthy and ready")
        else:
            st.error(f"❌ AI agents are unhealthy: {health_status.get('error', 'Unknown error')}")
        
        # Show model information
        st.markdown("**Available Models:**")
        model_configs = simple_model_manager.model_configs
        
        for model_name, config in model_configs.items():
            with st.expander(f"Model: {model_name}"):
                st.json(config)


if __name__ == "__main__":
    main()
