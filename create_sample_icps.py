"""
Create sample ICP profiles for testing
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data.database import get_database_session
from data.ai_models import ICPProfile
from datetime import datetime

def create_sample_icps():
    """Create sample ICP profiles"""
    session = get_database_session()
    
    try:
        # Sample ICP 1: SaaS Companies
        icp1 = ICPProfile(
            name="SaaS Companies - Mid Market",
            description="Mid-market SaaS companies looking for growth and efficiency solutions",
            ai_generated=True,
            ai_confidence_score=0.85,
            target_demographics={
                "industry": "SaaS",
                "company_size_min": 50,
                "company_size_max": 500,
                "revenue_range": "$1M - $50M",
                "locations": ["North America", "Europe", "Australia"]
            },
            psychographics={
                "growth_mindset": True,
                "tech_savvy": True,
                "data_driven": True,
                "innovation_focused": True
            },
            behavioral_patterns={
                "active_on_linkedin": True,
                "attends_tech_conferences": True,
                "uses_analytics_tools": True,
                "seeks_efficiency": True
            },
            pain_points=[
                "Scaling customer acquisition",
                "Improving conversion rates",
                "Reducing churn",
                "Optimizing sales processes",
                "Data-driven decision making"
            ],
            success_metrics={
                "mrr_growth": "20%+ YoY",
                "cac_ltv_ratio": "1:3 or better",
                "churn_rate": "<5% monthly"
            },
            ideal_timing={
                "funding_rounds": ["Series A", "Series B"],
                "growth_stage": "Scale-up",
                "seasonal_preferences": ["Q1", "Q4"]
            },
            budget_range={
                "min_budget": 10000,
                "max_budget": 100000,
                "currency": "USD",
                "decision_timeframe": "30-90 days"
            },
            decision_makers={
                "primary_roles": ["VP of Sales", "VP of Marketing", "CEO", "CTO"],
                "influence_hierarchy": ["CEO", "VP of Sales", "VP of Marketing", "CTO"],
                "stakeholder_priorities": ["Growth", "Efficiency", "ROI", "Scalability"]
            },
            performance_metrics={
                "total_leads": 0,
                "conversion_rate": 0.0,
                "avg_quality_score": 0.0,
                "last_activity": None
            }
        )
        
        # Sample ICP 2: E-commerce Companies
        icp2 = ICPProfile(
            name="E-commerce - Growing Brands",
            description="Growing e-commerce brands looking to optimize their online presence and sales",
            ai_generated=True,
            ai_confidence_score=0.78,
            target_demographics={
                "industry": "E-commerce",
                "company_size_min": 20,
                "company_size_max": 200,
                "revenue_range": "$500K - $20M",
                "locations": ["North America", "Europe"]
            },
            psychographics={
                "customer_focused": True,
                "brand_conscious": True,
                "growth_oriented": True,
                "tech_forward": True
            },
            behavioral_patterns={
                "active_on_social_media": True,
                "uses_analytics": True,
                "experiments_with_ads": True,
                "seeks_automation": True
            },
            pain_points=[
                "Increasing online visibility",
                "Converting website visitors",
                "Managing customer acquisition costs",
                "Scaling marketing efforts",
                "Improving customer retention"
            ],
            success_metrics={
                "revenue_growth": "30%+ YoY",
                "conversion_rate": "2%+",
                "customer_lifetime_value": "Increasing"
            },
            ideal_timing={
                "funding_rounds": ["Seed", "Series A"],
                "growth_stage": "Growth",
                "seasonal_preferences": ["Q3", "Q4"]
            },
            budget_range={
                "min_budget": 5000,
                "max_budget": 50000,
                "currency": "USD",
                "decision_timeframe": "15-60 days"
            },
            decision_makers={
                "primary_roles": ["Founder", "Marketing Director", "E-commerce Manager", "VP of Growth"],
                "influence_hierarchy": ["Founder", "Marketing Director", "E-commerce Manager"],
                "stakeholder_priorities": ["Growth", "Brand", "Customer Experience", "ROI"]
            },
            performance_metrics={
                "total_leads": 0,
                "conversion_rate": 0.0,
                "avg_quality_score": 0.0,
                "last_activity": None
            }
        )
        
        # Sample ICP 3: Professional Services
        icp3 = ICPProfile(
            name="Professional Services - Consulting",
            description="Consulting and professional services firms looking to modernize their operations",
            ai_generated=True,
            ai_confidence_score=0.82,
            target_demographics={
                "industry": "Professional Services",
                "company_size_min": 10,
                "company_size_max": 100,
                "revenue_range": "$1M - $10M",
                "locations": ["North America", "Europe", "Asia"]
            },
            psychographics={
                "client_focused": True,
                "quality_oriented": True,
                "relationship_based": True,
                "process_improvement": True
            },
            behavioral_patterns={
                "networks_professionally": True,
                "attends_industry_events": True,
                "values_relationships": True,
                "seeks_efficiency": True
            },
            pain_points=[
                "Client acquisition and retention",
                "Project management efficiency",
                "Time tracking and billing",
                "Knowledge management",
                "Scaling operations"
            ],
            success_metrics={
                "client_retention": "90%+",
                "project_margins": "20%+",
                "utilization_rate": "80%+"
            },
            ideal_timing={
                "funding_rounds": ["Bootstrapped", "Seed"],
                "growth_stage": "Established",
                "seasonal_preferences": ["Q1", "Q2"]
            },
            budget_range={
                "min_budget": 2000,
                "max_budget": 25000,
                "currency": "USD",
                "decision_timeframe": "60-120 days"
            },
            decision_makers={
                "primary_roles": ["Managing Partner", "Operations Director", "Practice Leader"],
                "influence_hierarchy": ["Managing Partner", "Operations Director", "Practice Leader"],
                "stakeholder_priorities": ["Efficiency", "Client Satisfaction", "Profitability", "Growth"]
            },
            performance_metrics={
                "total_leads": 0,
                "conversion_rate": 0.0,
                "avg_quality_score": 0.0,
                "last_activity": None
            }
        )
        
        # Add to database
        session.add(icp1)
        session.add(icp2)
        session.add(icp3)
        session.commit()
        
        print("Successfully created 3 sample ICP profiles:")
        print(f"1. {icp1.name} (ID: {icp1.id})")
        print(f"2. {icp2.name} (ID: {icp2.id})")
        print(f"3. {icp3.name} (ID: {icp3.id})")
        
    except Exception as e:
        session.rollback()
        print(f"Error creating sample ICPs: {str(e)}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    create_sample_icps()
