#!/usr/bin/env python3
"""
Test script for lead viewing functionality
"""
import sqlite3
import pandas as pd
from datetime import datetime
import random

def create_sample_leads():
    """Create sample leads for testing the lead viewing interface"""
    try:
        # Connect to database
        conn = sqlite3.connect('data/leads.db')
        cursor = conn.cursor()
        
        # Check if leads table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='leads'")
        if not cursor.fetchone():
            print("Creating leads table...")
            cursor.execute("""
                CREATE TABLE leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT,
                    last_name TEXT,
                    email TEXT,
                    company_name TEXT,
                    industry TEXT,
                    company_size TEXT,
                    location TEXT,
                    job_title TEXT,
                    icp_score REAL,
                    engagement_score REAL,
                    lead_score REAL,
                    status TEXT,
                    source TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        
        # Sample data
        companies = [
            "TechCorp Solutions", "DataFlow Inc", "CloudTech Systems", "AI Innovations",
            "Digital Dynamics", "Smart Solutions", "Future Tech", "Innovation Labs",
            "TechStart Inc", "Digital Ventures", "CloudFirst", "DataDriven Corp"
        ]
        
        industries = ["Technology", "Healthcare", "Finance", "E-commerce", "Manufacturing", "Education"]
        locations = ["San Francisco", "New York", "Austin", "Seattle", "Boston", "Chicago", "Denver", "Los Angeles"]
        job_titles = ["CEO", "CTO", "VP Engineering", "Head of Product", "Director of Technology", "VP Sales"]
        first_names = ["John", "Sarah", "Michael", "Emily", "David", "Lisa", "Robert", "Jennifer", "James", "Maria"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        sources = ["web_search", "social_media", "linkedin", "company_website", "industry_database"]
        statuses = ["discovered", "validated", "contacted", "qualified"]
        
        # Clear existing data
        cursor.execute("DELETE FROM leads")
        
        # Insert sample leads
        for i in range(50):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            company = random.choice(companies)
            industry = random.choice(industries)
            location = random.choice(locations)
            job_title = random.choice(job_titles)
            source = random.choice(sources)
            status = random.choice(statuses)
            
            # Generate realistic scores
            icp_score = round(random.uniform(60, 95), 2)
            engagement_score = round(random.uniform(50, 90), 2)
            lead_score = round((icp_score + engagement_score) / 2, 2)
            
            cursor.execute("""
                INSERT INTO leads (first_name, last_name, email, company_name, industry, 
                                 company_size, location, job_title, icp_score, engagement_score, 
                                 lead_score, status, source, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                first_name,
                last_name,
                f"{first_name.lower()}.{last_name.lower()}@{company.lower().replace(' ', '')}.com",
                company,
                industry,
                f"{random.randint(50, 1000)} employees",
                location,
                job_title,
                icp_score,
                engagement_score,
                lead_score,
                status,
                source,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
        
        conn.commit()
        conn.close()
        
        print("✅ Sample leads created successfully!")
        print("📊 Created 50 sample leads with various industries, locations, and scores")
        print("🚀 You can now test the lead viewing interface")
        
    except Exception as e:
        print(f"❌ Error creating sample leads: {e}")

def test_lead_viewing():
    """Test the lead viewing functionality"""
    try:
        # Connect to database
        conn = sqlite3.connect('data/leads.db')
        
        # Query all leads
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
        
        print("=" * 80)
        print("🧪 LEAD VIEWING TEST RESULTS")
        print("=" * 80)
        print(f"Total leads found: {len(df)}")
        
        if len(df) > 0:
            print("\n📈 LEAD SUMMARY:")
            print(f"• Total leads: {len(df)}")
            print(f"• Industries: {df['industry'].value_counts().to_dict()}")
            print(f"• Status distribution: {df['status'].value_counts().to_dict()}")
            print(f"• Date range: {df['created_at'].min()} to {df['created_at'].max()}")
            
            print("\n🎯 SAMPLE LEADS (First 5):")
            print("=" * 80)
            
            for idx, row in df.head(5).iterrows():
                print(f"\n{idx + 1}. {row['first_name']} {row['last_name']}")
                print(f"   Company: {row['company_name']}")
                print(f"   Industry: {row['industry']}")
                print(f"   Size: {row['company_size']}")
                print(f"   Location: {row['location']}")
                print(f"   Title: {row['job_title']}")
                print(f"   Email: {row['email']}")
                print(f"   Scores - ICP: {row['icp_score']:.2f}, Engagement: {row['engagement_score']:.2f}, Lead: {row['lead_score']:.2f}")
                print(f"   Status: {row['status']} | Source: {row['source']}")
                print(f"   Created: {row['created_at']}")
                print("-" * 60)
            
            print("\n✅ Lead viewing test completed successfully!")
            print("\n🌐 To view leads in the web interface:")
            print("   1. Run: python src/main.py")
            print("   2. Go to: http://localhost:8501")
            print("   3. Select: 'Lead Discovery Results' from the sidebar")
            print("   4. Choose: 'All Leads' or 'Discovery Sessions'")
        else:
            print("❌ No leads found. Run create_sample_leads() first.")
        
    except Exception as e:
        print(f"❌ Error testing lead viewing: {e}")

if __name__ == "__main__":
    print("🚀 MilliOutreacher Lead Viewing Test")
    print("=" * 50)
    
    # Create sample data
    create_sample_leads()
    
    # Test the functionality
    test_lead_viewing()
