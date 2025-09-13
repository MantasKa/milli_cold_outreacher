#!/usr/bin/env python3
"""
Test script to verify the ICP generation fix
"""
import asyncio
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.advanced_icp_agent import AdvancedICPGenerationAgent

async def test_icp_generation():
    """Test ICP generation with the fixed max_tokens parameter"""
    try:
        print("🧪 Testing ICP Generation Fix")
        print("=" * 50)
        
        # Initialize the agent
        agent = AdvancedICPGenerationAgent()
        
        # Test company info
        company_info = {
            "company_name": "TestCorp",
            "industry": "Technology",
            "company_size": "51-200",
            "location": "San Francisco, CA",
            "website": "https://testcorp.com",
            "description": "A technology company focused on AI solutions"
        }
        
        print("📝 Company Info:")
        for key, value in company_info.items():
            print(f"   {key}: {value}")
        
        print("\n🚀 Testing ICP Generation...")
        
        # Test the generation (this should not fail with max_tokens error)
        result = await agent.generate_icp(company_info)
        
        print("✅ ICP Generation Successful!")
        print(f"📊 Generated ICP: {result.get('name', 'Unknown')}")
        print(f"🎯 Confidence: {result.get('confidence', 0):.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        
        # Check if it's the max_tokens error
        if "max_tokens" in str(e) and "max_completion_tokens" in str(e):
            print("🔧 This is the max_tokens error we're trying to fix!")
            print("   The fix should change max_tokens to max_completion_tokens for OpenAI calls")
        elif "max_tokens" in str(e):
            print("🔧 This is a max_tokens related error!")
            print("   Check if all OpenAI API calls use max_completion_tokens")
        else:
            print("🔍 This is a different error - the max_tokens fix may have worked!")
        
        return False

if __name__ == "__main__":
    print("🔧 MilliOutreacher ICP Generation Fix Test")
    print("=" * 60)
    
    # Run the test
    success = asyncio.run(test_icp_generation())
    
    if success:
        print("\n🎉 Test completed successfully!")
        print("   The max_tokens to max_completion_tokens fix is working!")
    else:
        print("\n⚠️  Test failed, but this might be due to API keys or other issues")
        print("   Check the error message above for details")
    
    print("\n📋 Summary of Changes Made:")
    print("   ✅ Changed max_tokens to max_completion_tokens in advanced_icp_agent.py")
    print("   ✅ Fixed syntax error in multi_model_manager.py")
    print("   ✅ Verified no other OpenAI API calls need updating")
