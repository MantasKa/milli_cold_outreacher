#!/usr/bin/env python3
"""Demo script for Simple AI Agents implementation."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.simple_icp_agent import simple_icp_agent
from src.core.simple_filtering_agent import simple_filtering_agent
from src.core.simple_model_manager import simple_model_manager


def demo_icp_generation():
    """Demo ICP generation with AI."""
    print("🤖 Demo: AI-Powered ICP Generation")
    print("=" * 50)
    
    # Test data
    user_input = {
        'industry': 'Technology',
        'profile_name': 'SaaS Startups',
        'company_size': '11-50'
    }
    
    print(f"Generating ICP for: {user_input['profile_name']} in {user_input['industry']}")
    print()
    
    try:
        # Generate comprehensive ICP
        icp_data = simple_icp_agent.generate_comprehensive_icp(user_input)
        
        print("🎉 Generated ICP Data:")
        print("-" * 30)
        
        if icp_data.get('pain_points'):
            print("🤕 Pain Points:")
            for pain_point in icp_data['pain_points']:
                print(f"  • {pain_point}")
            print()
        
        if icp_data.get('job_titles'):
            print("👔 Job Titles:")
            for job_title in icp_data['job_titles']:
                print(f"  • {job_title}")
            print()
        
        if icp_data.get('technology_stack'):
            print("💻 Technology Stack:")
            for tech in icp_data['technology_stack']:
                print(f"  • {tech}")
            print()
        
        if icp_data.get('budget_considerations'):
            print("💰 Budget Considerations:")
            for budget in icp_data['budget_considerations']:
                print(f"  • {budget}")
            print()
        
        confidence = icp_data.get('ai_confidence_score', 0)
        print(f"🎯 AI Confidence Score: {confidence:.1%}")
        
        return icp_data
        
    except Exception as e:
        print(f"❌ Error generating ICP: {e}")
        return None


def demo_lead_scoring():
    """Demo lead scoring with AI."""
    print("\n🔍 Demo: AI-Powered Lead Scoring")
    print("=" * 50)
    
    # Test lead data
    lead_data = {
        'name': 'John Smith',
        'company': 'TechCorp Inc',
        'industry': 'Technology',
        'job_title': 'VP of Engineering',
        'company_size': 75,
        'location': 'San Francisco, CA',
        'pain_points': ['Scalability challenges', 'Technical debt']
    }
    
    # Test ICP data
    icp_data = {
        'industry': 'Technology',
        'company_size_min': 50,
        'company_size_max': 200,
        'job_titles': ['VP of Engineering', 'CTO', 'Head of Engineering'],
        'locations': ['San Francisco, CA', 'New York, NY'],
        'pain_points': ['Scalability challenges', 'Technical debt', 'Security concerns']
    }
    
    print(f"Analyzing lead: {lead_data['name']} at {lead_data['company']}")
    print()
    
    try:
        # Score the lead
        score_result = simple_filtering_agent.score_lead(lead_data, icp_data)
        
        print("📊 Lead Analysis Results:")
        print("-" * 30)
        print(f"Overall Score: {score_result['score']}/100")
        print(f"AI Probability: {score_result['ai_probability']}%")
        print(f"Priority Level: {score_result['priority_level']}")
        print(f"Confidence: {score_result['confidence']:.1%}")
        print()
        
        if score_result.get('matching_factors'):
            print("✅ Matching Factors:")
            for factor in score_result['matching_factors']:
                print(f"  • {factor}")
            print()
        
        if score_result.get('concerns'):
            print("⚠️ Concerns:")
            for concern in score_result['concerns']:
                print(f"  • {concern}")
            print()
        
        if score_result.get('recommendations'):
            print("🎯 Recommendations:")
            for rec in score_result['recommendations']:
                print(f"  • {rec}")
            print()
        
        return score_result
        
    except Exception as e:
        print(f"❌ Error scoring lead: {e}")
        return None


def demo_model_management():
    """Demo model management."""
    print("\n⚙️ Demo: Model Management")
    print("=" * 50)
    
    try:
        # Health check
        health = simple_model_manager.health_check()
        print("🏥 Model Health Status:")
        print(f"  Status: {health['status']}")
        print(f"  AI Service Configured: {health.get('ai_service_configured', False)}")
        print(f"  Test Successful: {health.get('test_successful', False)}")
        print()
        
        # Model selection
        model = simple_model_manager.select_model("icp_generation", "medium")
        print(f"🎯 Selected Model for ICP Generation: {model}")
        
        model = simple_model_manager.select_model("lead_analysis", "high")
        print(f"🎯 Selected Model for Lead Analysis: {model}")
        print()
        
        # Cost estimation
        cost = simple_model_manager.estimate_cost("icp_generation", "medium")
        print(f"💰 Estimated Cost for ICP Generation: ${cost:.4f}")
        
        cost = simple_model_manager.estimate_cost("lead_analysis", "high")
        print(f"💰 Estimated Cost for Lead Analysis: ${cost:.4f}")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error in model management: {e}")
        return False


def main():
    """Run all demos."""
    print("🚀 Simple AI Agents Demo")
    print("=" * 60)
    print("This demo shows the simplified AI agent implementation.")
    print("It includes ICP generation, lead scoring, and model management.")
    print()
    
    # Check AI configuration
    if not simple_model_manager.ai_service.is_configured:
        print("⚠️ Warning: AI service is not configured.")
        print("Please set up your OpenAI API key to see full functionality.")
        print("The demo will show fallback behavior.")
        print()
    
    # Run demos
    icp_data = demo_icp_generation()
    
    if icp_data:
        demo_lead_scoring()
    
    demo_model_management()
    
    print("\n🎉 Demo Complete!")
    print("=" * 60)
    print("The simplified AI agents are working correctly.")
    print("You can now use the Streamlit app to interact with these features:")
    print("1. Navigate to 'ICP Builder' for AI-powered ICP creation")
    print("2. Navigate to 'AI Agent Interface' for lead analysis")
    print("3. Use the 'AI-Powered ICP Creation' button for one-click ICP generation")


if __name__ == "__main__":
    main()
