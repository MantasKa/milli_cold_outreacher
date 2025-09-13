#!/usr/bin/env python3
"""
Demo script for AI-powered ICP Builder features.
This script demonstrates the AI capabilities without requiring the full Streamlit app.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.ai_icp_service import ai_icp_service, AISuggestion, ICPAnalysis


def demo_ai_suggestions():
    """Demonstrate AI-powered ICP suggestions."""
    print("🤖 AI-Powered ICP Suggestions Demo")
    print("=" * 50)
    
    # Demo 1: Generate suggestions for Technology industry
    print("\n1. Generating AI suggestions for Technology industry...")
    suggestions = ai_icp_service.generate_icp_suggestions("Technology")
    
    print(f"Generated {len(suggestions)} AI suggestions:")
    for i, suggestion in enumerate(suggestions[:5], 1):
        print(f"\n{i}. {suggestion.category}")
        print(f"   Suggestion: {suggestion.suggestion}")
        print(f"   Confidence: {suggestion.confidence:.0%}")
        print(f"   Reasoning: {suggestion.reasoning}")
    
    # Demo 2: Generate suggestions for Healthcare industry
    print("\n\n2. Generating AI suggestions for Healthcare industry...")
    suggestions = ai_icp_service.generate_icp_suggestions("Healthcare")
    
    print(f"Generated {len(suggestions)} AI suggestions:")
    for i, suggestion in enumerate(suggestions[:3], 1):
        print(f"\n{i}. {suggestion.category}")
        print(f"   Suggestion: {suggestion.suggestion}")
        print(f"   Confidence: {suggestion.confidence:.0%}")


def demo_icp_analysis():
    """Demonstrate AI-powered ICP analysis."""
    print("\n\n🔍 AI-Powered ICP Analysis Demo")
    print("=" * 50)
    
    # Sample ICP profile data
    sample_icp = {
        "name": "SaaS Startups",
        "industry": "Technology",
        "company_size_min": 10,
        "company_size_max": 200,
        "locations": ["United States", "Canada"],
        "job_titles": ["CEO", "CTO", "VP of Sales"],
        "pain_points": ["Lead Generation", "Customer Acquisition", "Scalability"],
        "budget_range": "5k-25k",
        "technology_stack": ["AWS", "Google Cloud", "Salesforce"]
    }
    
    print("Analyzing sample ICP profile...")
    print(f"Profile: {sample_icp['name']} ({sample_icp['industry']})")
    
    try:
        analysis = ai_icp_service.analyze_icp_profile(sample_icp)
        
        print(f"\n✅ Strengths ({len(analysis.strengths)}):")
        for strength in analysis.strengths[:3]:
            print(f"   • {strength}")
        
        print(f"\n⚠️ Areas for Improvement ({len(analysis.weaknesses)}):")
        for weakness in analysis.weaknesses[:3]:
            print(f"   • {weakness}")
        
        print(f"\n💡 Recommendations ({len(analysis.recommendations)}):")
        for rec in analysis.recommendations[:3]:
            print(f"   • {rec}")
        
        print(f"\n📊 Market Insights ({len(analysis.market_insights)}):")
        for insight in analysis.market_insights[:2]:
            print(f"   • {insight}")
            
    except Exception as e:
        print(f"Error in AI analysis: {e}")
        print("Note: This requires a valid OpenAI API key in your environment.")


def demo_lead_qualification():
    """Demonstrate AI-powered lead qualification questions."""
    print("\n\n❓ AI-Powered Lead Qualification Demo")
    print("=" * 50)
    
    sample_icp = {
        "name": "Healthcare SMBs",
        "industry": "Healthcare",
        "company_size_min": 50,
        "company_size_max": 500,
        "locations": ["United States"],
        "job_titles": ["IT Director", "Compliance Officer", "Operations Manager"],
        "pain_points": ["Compliance", "Data Security", "Workflow Efficiency"],
        "budget_range": "10k-25k",
        "technology_stack": ["Epic", "Cerner", "Microsoft"]
    }
    
    print("Generating qualification questions for Healthcare SMBs...")
    
    try:
        questions = ai_icp_service.suggest_lead_qualification_questions(sample_icp)
        
        print(f"Generated {len(questions)} qualification questions:")
        for i, question in enumerate(questions[:8], 1):
            print(f"\n{i}. {question}")
            
    except Exception as e:
        print(f"Error generating questions: {e}")
        print("Note: This requires a valid OpenAI API key in your environment.")


def demo_personalized_messaging():
    """Demonstrate AI-powered personalized messaging."""
    print("\n\n📧 AI-Powered Personalized Messaging Demo")
    print("=" * 50)
    
    sample_lead = {
        "name": "John Smith",
        "company": "MedTech Solutions",
        "industry": "Healthcare",
        "job_title": "IT Director"
    }
    
    sample_icp = {
        "name": "Healthcare SMBs",
        "industry": "Healthcare",
        "pain_points": ["Compliance", "Data Security", "Workflow Efficiency"],
        "job_titles": ["IT Director", "Compliance Officer", "Operations Manager"]
    }
    
    print("Generating personalized outreach message...")
    print(f"Lead: {sample_lead['name']} - {sample_lead['job_title']} at {sample_lead['company']}")
    
    try:
        message = ai_icp_service.generate_personalized_outreach_message(sample_lead, sample_icp)
        
        print(f"\nGenerated Message:")
        print("-" * 30)
        print(message)
        print("-" * 30)
        
    except Exception as e:
        print(f"Error generating message: {e}")
        print("Note: This requires a valid OpenAI API key in your environment.")


def main():
    """Run all AI demos."""
    print("🚀 AI-Powered ICP Builder Demo")
    print("=" * 60)
    print("This demo showcases the AI capabilities of the ICP Builder.")
    print("Note: Some features require a valid OpenAI API key.")
    print("=" * 60)
    
    # Check AI configuration
    if not ai_icp_service.is_configured:
        print("\n⚠️ WARNING: AI features not configured.")
        print("To test full AI features, set your OPENAI_API_KEY environment variable.")
        print("This demo will show limited functionality without API access.")
        print()
    else:
        print("\n✅ AI features are configured and ready!")
        print()
    
    # Run demos
    demo_ai_suggestions()
    demo_icp_analysis()
    demo_lead_qualification()
    demo_personalized_messaging()
    
    print("\n\n✅ Demo completed!")
    print("\nTo use these features in the full application:")
    print("1. Set your OPENAI_API_KEY environment variable")
    print("2. Run: streamlit run src/main.py")
    print("3. Navigate to 'ICP Builder' and 'AI Lead Analysis' pages")


if __name__ == "__main__":
    main()
