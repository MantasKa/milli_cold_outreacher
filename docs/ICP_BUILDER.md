# ICP Builder Wizard

The ICP (Ideal Customer Profile) Builder is a comprehensive tool that helps SMBs define their ideal customers through an intuitive wizard interface. This feature is essential for creating targeted outreach campaigns and improving lead quality.

## Features

### 🎯 ICP Profile Creation
- **Multi-step wizard** with guided questionnaire
- **Industry selection** from 20+ predefined industries
- **Company size targeting** with flexible ranges
- **Location targeting** across major markets
- **Job title/role filtering** with custom additions
- **Pain point identification** for targeted messaging
- **Budget range specification** for qualification
- **Technology stack matching** for better targeting

### 📊 Analytics Dashboard
- **Key metrics** display (total leads, average ICP score, response rates)
- **Visual charts** showing lead distribution and performance
- **Lead scoring analysis** with histogram visualization
- **Top scoring leads** table for prioritization
- **ICP profile comparison** for A/B testing

### 🔍 Smart Lead Scoring
- **Weighted scoring algorithm** based on multiple criteria:
  - Industry match (30% weight)
  - Company size match (25% weight)
  - Job title match (20% weight)
  - Location match (15% weight)
  - Technology stack match (10% weight)
- **Automatic lead scoring** when leads are imported
- **Real-time score updates** as ICP profiles are modified

## Technical Implementation

### Database Schema
The ICP Builder uses the following database tables:

```sql
-- ICP Profiles table
CREATE TABLE icp_profiles (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name VARCHAR(255) NOT NULL,
    industry VARCHAR(100),
    company_size_min INTEGER,
    company_size_max INTEGER,
    locations JSON,  -- Array of target locations
    job_titles JSON,  -- Array of target job titles
    pain_points JSON,  -- Array of pain points
    budget_range VARCHAR(50),
    technology_stack JSON,  -- Array of technologies
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Service Layer
The `ICPService` class handles all business logic:

- **Profile Management**: Create, read, update, delete ICP profiles
- **Lead Scoring**: Calculate match scores between leads and ICP profiles
- **Analytics**: Generate performance metrics and insights
- **Validation**: Ensure data integrity and completeness

### UI Components
- **ICPWizard**: Main wizard interface with step-by-step form
- **ICPAnalytics**: Analytics dashboard with charts and metrics
- **Responsive design** optimized for desktop and mobile

## Usage Guide

### Creating an ICP Profile

1. **Navigate** to the ICP Builder page
2. **Fill out the wizard** with the following steps:
   - **Step 1**: Basic information (name, industry)
   - **Step 2**: Company size range
   - **Step 3**: Target locations
   - **Step 4**: Job titles and roles
   - **Step 5**: Pain points and challenges
   - **Step 6**: Budget and technology stack
   - **Step 7**: Additional criteria
3. **Submit** the form to create the profile

### Managing ICP Profiles

- **View existing profiles** in expandable cards
- **Edit profiles** by clicking the Edit button
- **Delete profiles** with confirmation
- **Use profiles** for campaigns by clicking "Use for Campaign"

### Analyzing Performance

1. **Navigate** to ICP Analytics
2. **Select a profile** from the dropdown
3. **View key metrics** and performance charts
4. **Compare profiles** by selecting multiple profiles

## API Reference

### ICPService Methods

```python
# Create a new ICP profile
icp_profile = icp_service.create_icp_profile(user_id, icp_data)

# Get user's ICP profiles
profiles = icp_service.get_user_icp_profiles(user_id)

# Get specific ICP profile
profile = icp_service.get_icp_profile(profile_id, user_id)

# Update ICP profile
success = icp_service.update_icp_profile(profile_id, user_id, icp_data)

# Delete ICP profile
success = icp_service.delete_icp_profile(profile_id, user_id)

# Calculate lead ICP score
score = icp_service.calculate_lead_icp_score(lead, icp_profile)

# Score all leads for an ICP profile
scored_leads = icp_service.score_leads_for_icp(user_id, icp_profile_id)

# Get ICP analytics
analytics = icp_service.get_icp_analytics(user_id, icp_profile_id)

# Validate ICP data
is_valid, errors = icp_service.validate_icp_data(icp_data)
```

## Configuration

### Industry Options
The system includes 20+ predefined industries:
- Technology, Healthcare, Finance, Manufacturing, Retail
- Education, Real Estate, Consulting, Marketing, E-commerce
- SaaS, Non-profit, Government, Energy, Transportation
- Media, Entertainment, Sports, Food & Beverage, Other

### Company Size Ranges
- Startup (1-10 employees)
- Small Business (11-50 employees)
- Medium Business (51-200 employees)
- Large Business (201-500 employees)
- Enterprise (501-1000 employees)
- Large Enterprise (1000+ employees)

### Job Title Categories
- C-Level: CEO, CTO, CMO
- VPs: VP of Sales, VP of Marketing, VP of Engineering
- Directors: Director of Sales, Director of Marketing, Director of Operations
- Managers: Sales Manager, Marketing Manager, Product Manager
- Founders: Founder, Co-Founder, Owner, President
- Specialists: Business Development, Head of Sales, etc.

## Best Practices

### ICP Profile Creation
1. **Be specific** about your target industry and company size
2. **Include multiple job titles** that could be decision makers
3. **Identify real pain points** your solution addresses
4. **Set realistic budget ranges** based on your pricing
5. **Include relevant technologies** your prospects use

### Lead Scoring Optimization
1. **Regularly review** and update ICP profiles based on performance
2. **Focus on high-scoring leads** (80%+ match) for immediate outreach
3. **Use medium-scoring leads** (50-79% match) for nurturing campaigns
4. **Analyze low-scoring leads** to improve ICP profile accuracy

### Analytics Usage
1. **Monitor response rates** by ICP profile to identify best performers
2. **Compare profiles** to understand which characteristics drive results
3. **Track meeting booking rates** to measure ICP effectiveness
4. **Use insights** to refine targeting and messaging

## Troubleshooting

### Common Issues

**Q: ICP profile not saving**
- Check that all required fields are filled
- Ensure user is authenticated
- Verify database connection

**Q: Lead scores seem inaccurate**
- Review ICP profile criteria for accuracy
- Check lead data completeness
- Verify scoring algorithm weights

**Q: Analytics not displaying**
- Ensure leads are associated with ICP profiles
- Check that campaigns have been run
- Verify data exists in the database

### Debug Mode
Enable debug logging to troubleshoot issues:

```python
import logging
logging.getLogger('src.core.icp_service').setLevel(logging.DEBUG)
```

## Future Enhancements

- **AI-powered ICP suggestions** based on successful campaigns
- **Dynamic ICP updates** based on market changes
- **Integration with CRM systems** for automatic profile sync
- **Advanced segmentation** with multiple ICP profiles per campaign
- **Predictive analytics** for lead quality forecasting

## Support

For technical support or feature requests, please refer to the main project documentation or contact the development team.
