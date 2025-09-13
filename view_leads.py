#!/usr/bin/env python3
"""
Quick script to view existing leads from the database
"""
import sqlite3
import pandas as pd
from datetime import datetime

def view_leads():
    """View all leads from the database"""
    try:
        # Connect to the database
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
        
        print("=" * 80)
        print("MILLIOUTREACHER - EXISTING LEADS")
        print("=" * 80)
        print(f"Total leads found: {len(df)}")
        print("=" * 80)
        
        if len(df) > 0:
            # Display summary
            print("\nLEAD SUMMARY:")
            print(f"• Total leads: {len(df)}")
            print(f"• Industries: {df['industry'].value_counts().to_dict()}")
            print(f"• Status distribution: {df['status'].value_counts().to_dict()}")
            print(f"• Date range: {df['created_at'].min()} to {df['created_at'].max()}")
            
            print("\n" + "=" * 80)
            print("SAMPLE LEADS (First 10):")
            print("=" * 80)
            
            # Display first 10 leads in a nice format
            for idx, row in df.head(10).iterrows():
                print(f"\n{idx + 1}. {row['first_name']} {row['last_name']}")
                print(f"   Company: {row['company_name']}")
                print(f"   Industry: {row['industry']}")
                print(f"   Size: {row['company_size']} employees")
                print(f"   Location: {row['location']}")
                print(f"   Title: {row['job_title']}")
                print(f"   Email: {row['email']}")
                print(f"   Scores - ICP: {row['icp_score']:.2f}, Engagement: {row['engagement_score']:.2f}, Lead: {row['lead_score']:.2f}")
                print(f"   Status: {row['status']} | Source: {row['source']}")
                print(f"   Created: {row['created_at']}")
                print("-" * 60)
            
            if len(df) > 10:
                print(f"\n... and {len(df) - 10} more leads")
            
            # Export options
            print("\n" + "=" * 80)
            print("EXPORT OPTIONS:")
            print("=" * 80)
            print("1. Export to CSV:")
            print("   df.to_csv('my_leads.csv', index=False)")
            print("\n2. Export to Excel:")
            print("   df.to_excel('my_leads.xlsx', index=False)")
            print("\n3. View in web interface:")
            print("   - Go to http://localhost:8501")
            print("   - Select 'AI Agent' → 'Lead Filtering'")
            print("   - Upload the CSV file you exported")
        
        conn.close()
        
    except Exception as e:
        print(f"Error viewing leads: {e}")

if __name__ == "__main__":
    view_leads()
