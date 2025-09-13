"""
Test script for ICP management functionality
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import asyncio
import requests
import json
from data.database import get_database_session
from data.ai_models import ICPProfile

def test_database_connection():
    """Test database connection and ICP profiles"""
    print("Testing database connection...")
    
    try:
        session = get_database_session()
        
        # Count ICP profiles
        count = session.query(ICPProfile).count()
        print(f"Found {count} ICP profiles in database")
        
        # List all profiles
        profiles = session.query(ICPProfile).all()
        for profile in profiles:
            print(f"- {profile.name} (ID: {profile.id})")
        
        session.close()
        return True
        
    except Exception as e:
        print(f"Database connection failed: {str(e)}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\nTesting API endpoints...")
    
    base_url = "http://localhost:8000/api/ai"
    
    try:
        # Test ICP profiles endpoint
        print("Testing GET /icp/profiles...")
        response = requests.get(f"{base_url}/icp/profiles")
        
        if response.status_code == 200:
            profiles = response.json()
            print(f"✓ Successfully retrieved {len(profiles)} ICP profiles")
            
            for profile in profiles:
                print(f"  - {profile['name']} (ID: {profile['id']})")
        else:
            print(f"✗ Failed to retrieve ICP profiles: {response.status_code}")
            print(f"  Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ API server not running. Please start the server first:")
        print("  python src/main.py")
    except Exception as e:
        print(f"✗ API test failed: {str(e)}")

def test_lead_generation():
    """Test lead generation from ICP"""
    print("\nTesting lead generation...")
    
    base_url = "http://localhost:8000/api/ai"
    
    try:
        # First get ICP profiles
        response = requests.get(f"{base_url}/icp/profiles")
        if response.status_code != 200:
            print("✗ Cannot test lead generation - no ICP profiles available")
            return
        
        profiles = response.json()
        if not profiles:
            print("✗ Cannot test lead generation - no ICP profiles found")
            return
        
        # Use first profile for testing
        icp_id = profiles[0]['id']
        print(f"Testing lead generation with ICP ID: {icp_id}")
        
        # Prepare search parameters
        search_params = {
            "max_leads": 10,
            "search_depth": "shallow",
            "include_social_media": True,
            "include_web_search": True,
            "min_confidence": 0.6,
            "search_timeout": 60,
            "enable_validation": True,
            "save_to_database": False
        }
        
        # Test lead generation
        response = requests.post(
            f"{base_url}/icp/{icp_id}/generate-leads",
            json=search_params
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Lead generation successful!")
            print(f"  - Total leads found: {result.get('total_leads_found', 0)}")
            print(f"  - High quality leads: {result.get('high_quality_leads', 0)}")
            print(f"  - Discovery time: {result.get('discovery_time', 0):.1f}s")
        else:
            print(f"✗ Lead generation failed: {response.status_code}")
            print(f"  Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ API server not running. Please start the server first:")
        print("  python src/main.py")
    except Exception as e:
        print(f"✗ Lead generation test failed: {str(e)}")

def main():
    """Main test function"""
    print("🧪 Testing ICP Management Functionality")
    print("=" * 50)
    
    # Test database
    db_success = test_database_connection()
    
    if db_success:
        # Test API endpoints
        test_api_endpoints()
        
        # Test lead generation
        test_lead_generation()
    
    print("\n" + "=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    main()
