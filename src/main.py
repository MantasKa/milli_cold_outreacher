"""
Main Application Entry Point
MilliOutreacher AI Agent Application
"""
import streamlit as st
import asyncio
import logging
import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

# Import UI components
from ui.components.ai_agent_interface import AIAgentInterface
from ui.components.ai_insights_dashboard import AIInsightsDashboard
from ui.components.icp_management_interface import ICPManagementInterface
from ui.components.lead_viewing_interface import LeadViewingInterface

# Import AI components
from core.ai_orchestrator import AIOrchestrator
from monitoring.ai_monitoring import AIMonitoring

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main application entry point"""
    try:
        # Initialize AI orchestrator
        orchestrator = AIOrchestrator()
        
        # Initialize monitoring
        monitoring = AIMonitoring()
        
        # Start monitoring
        asyncio.create_task(monitoring.start_monitoring())
        
        # Create main interface with navigation
        st.set_page_config(
            page_title="MilliOutreacher AI Agent",
            page_icon="🤖",
            layout="wide"
        )
        
        # Sidebar navigation
        with st.sidebar:
            st.title("🤖 MilliOutreacher")
            st.markdown("AI-powered lead generation and ICP analysis")
            
            page = st.selectbox(
                "Select Interface",
                ["AI Agent", "ICP Management", "Lead Discovery Results", "Analytics Dashboard"]
            )
        
        # Render selected interface
        if page == "AI Agent":
            interface = AIAgentInterface()
            interface.render_interface()
        elif page == "ICP Management":
            icp_interface = ICPManagementInterface()
            icp_interface.render_interface()
        elif page == "Lead Discovery Results":
            lead_interface = LeadViewingInterface()
            lead_interface.render_interface()
        elif page == "Analytics Dashboard":
            dashboard = AIInsightsDashboard()
            await dashboard.render_dashboard()
        
    except Exception as e:
        logger.error(f"Error starting application: {str(e)}")
        st.error(f"Application error: {str(e)}")

async def run_dashboard():
    """Run the analytics dashboard"""
    try:
        # Initialize dashboard
        dashboard = AIInsightsDashboard()
        
        # Render the dashboard
        await dashboard.render_dashboard()
        
    except Exception as e:
        logger.error(f"Error starting dashboard: {str(e)}")
        st.error(f"Dashboard error: {str(e)}")

if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "dashboard":
        asyncio.run(run_dashboard())
    else:
        asyncio.run(main())
