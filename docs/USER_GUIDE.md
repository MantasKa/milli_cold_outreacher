# MilliOutreacher User Guide

## Getting Started

MilliOutreacher is an AI-powered lead discovery platform that helps you find and validate potential customers based on your Ideal Customer Profile (ICP). This guide will walk you through using the platform effectively.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Creating ICP Profiles](#creating-icp-profiles)
3. [Lead Discovery](#lead-discovery)
4. [Lead Validation](#lead-validation)
5. [Analytics Dashboard](#analytics-dashboard)
6. [API Usage](#api-usage)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

## Quick Start

### 1. Access the Platform

- **Web Dashboard**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Endpoint**: http://localhost:8000

### 2. First Steps

1. **Create an ICP Profile**: Define your ideal customer characteristics
2. **Configure Search Parameters**: Set up how you want to discover leads
3. **Run Lead Discovery**: Let AI find potential customers
4. **Validate Leads**: Review and score discovered leads
5. **Export Results**: Download your lead list for outreach

## Creating ICP Profiles

### What is an ICP Profile?

An Ideal Customer Profile (ICP) is a detailed description of your perfect customer. It includes characteristics like industry, company size, location, technology stack, and pain points.

### Creating Your First ICP Profile

1. **Navigate to ICP Builder** in the dashboard
2. **Fill in Basic Information**:
   - Industry (e.g., Technology, Healthcare, Finance)
   - Company Size (e.g., Small, Mid-size, Large, Enterprise)
   - Location (e.g., San Francisco, CA or Remote)

3. **Define Decision Makers**:
   - Job titles (e.g., CTO, VP Engineering, Marketing Director)
   - Seniority levels
   - Department focus

4. **Specify Technology Stack**:
   - Programming languages (e.g., Python, JavaScript, Java)
   - Cloud platforms (e.g., AWS, Azure, GCP)
   - Tools and frameworks (e.g., Docker, Kubernetes, React)

5. **Identify Pain Points**:
   - Common challenges (e.g., scaling issues, security concerns)
   - Business problems (e.g., cost optimization, efficiency)
   - Technical debt

6. **Set Budget and Revenue Ranges**:
   - Budget range (e.g., $10K-50K, $50K-100K)
   - Revenue range (e.g., $1M-10M, $10M-50M)
   - Growth stage (e.g., Startup, Growth, Mature)

### ICP Profile Examples

#### Technology Startup ICP
```json
{
  "industry": "technology",
  "company_size": "small",
  "location": "San Francisco, CA",
  "decision_makers": ["CTO", "VP Engineering"],
  "technology_stack": ["Python", "AWS", "Docker"],
  "pain_points": ["scaling challenges", "technical debt"],
  "budget_range": "startup",
  "revenue_range": "1M-10M",
  "growth_stage": "startup"
}
```

#### Enterprise Healthcare ICP
```json
{
  "industry": "healthcare",
  "company_size": "enterprise",
  "location": "United States",
  "decision_makers": ["CIO", "IT Director", "Compliance Officer"],
  "technology_stack": ["Java", "Azure", "HIPAA-compliant"],
  "pain_points": ["compliance requirements", "data security"],
  "budget_range": "enterprise",
  "revenue_range": "100M+",
  "growth_stage": "mature"
}
```

## Lead Discovery

### Understanding Lead Discovery

Lead discovery uses AI to search multiple sources and find companies that match your ICP profile. The system generates search strategies and executes them across web search, social media, and industry databases.

### Starting a Discovery Session

1. **Select Your ICP Profile** from the dropdown
2. **Configure Search Parameters**:
   - **Max Leads**: Number of leads to discover (1-1000)
   - **Search Depth**: How thorough the search should be
     - Shallow: Quick search, basic results
     - Medium: Balanced search, good coverage
     - Deep: Comprehensive search, maximum results
   - **Sources**: Choose data sources to search
     - Web Search: General web search results
     - Social Media: LinkedIn, Twitter, Facebook
     - Industry Databases: Specialized B2B databases

3. **Set Validation Threshold**: Minimum score (0-1) for lead validation
4. **Add Focus Areas** (optional):
   - Industry focus
   - Location focus
   - Company size focus
   - Technology focus
   - Pain point focus

5. **Click "Discover Leads"** to start the process

### Search Strategy Generation

The AI automatically generates search strategies based on your ICP:

- **Web Search Queries**: "Find mid-size technology companies in San Francisco"
- **Social Media Terms**: "CTO at Python companies", "VP Engineering at SaaS startups"
- **Industry Database Searches**: "Technology companies with 100-500 employees"

### Monitoring Discovery Progress

- **Real-time Updates**: See leads being discovered in real-time
- **Progress Bar**: Track completion percentage
- **Source Breakdown**: See which sources are finding leads
- **Quality Metrics**: Monitor lead quality as they're discovered

### Discovery Results

After discovery completes, you'll see:

- **Total Leads Found**: Number of companies discovered
- **Source Breakdown**: Leads by data source
- **Quality Distribution**: High, medium, low quality leads
- **Discovery Time**: How long the process took
- **Search Strategies Used**: What queries were executed

## Lead Validation

### Understanding Lead Validation

Lead validation uses AI to score each discovered lead against your ICP criteria. It evaluates how well each company matches your ideal customer profile.

### Validation Process

1. **Automatic Validation**: All discovered leads are automatically validated
2. **Scoring**: Each lead receives a score from 0-1 based on ICP match
3. **Reasoning**: AI provides explanations for the scores
4. **Confidence**: Each validation includes a confidence level

### Validation Criteria

The AI evaluates leads based on:

- **Industry Match**: Does the company operate in your target industry?
- **Company Size**: Does the company size match your criteria?
- **Location**: Is the company in your target location?
- **Technology Stack**: Do they use your target technologies?
- **Pain Points**: Do they have the challenges you solve?
- **Decision Makers**: Do they have the right job titles?

### Validation Results

Each validated lead shows:

- **Validation Score**: 0-1 scale (higher is better)
- **Is Validated**: Boolean indicating if it meets your threshold
- **Validation Reasons**: Why the lead scored as it did
- **Confidence**: How confident the AI is in the validation
- **Quality Level**: High, medium, or low quality

### Quality Levels

- **High Quality (0.8-1.0)**: Excellent match, prioritize for outreach
- **Medium Quality (0.5-0.8)**: Good match, consider for outreach
- **Low Quality (0.0-0.5)**: Poor match, may not be worth pursuing

### Manual Review

You can:

- **Review Validation Reasons**: Understand why leads scored as they did
- **Adjust Validation Threshold**: Change the minimum score for validation
- **Re-validate Leads**: Run validation again with different criteria
- **Export Validated Leads**: Download only the leads that meet your threshold

## Analytics Dashboard

### Overview Tab

The overview provides a high-level view of your lead discovery performance:

- **Total Sessions**: Number of discovery sessions run
- **Total Leads**: Total leads discovered across all sessions
- **Validation Rate**: Percentage of leads that meet your criteria
- **Average Discovery Time**: How long discovery typically takes
- **Top Industries**: Most common industries in your leads
- **Top Locations**: Most common locations in your leads

### Performance Tab

Detailed performance metrics:

- **Lead Discovery Sessions**: Session count over time
- **Leads Discovered**: Leads found over time
- **Validation Rates**: Validation success rates
- **Quality Distribution**: Breakdown of lead quality
- **Source Performance**: Which sources find the best leads
- **Search Strategy Effectiveness**: Which strategies work best

### Learning Tab

AI learning insights:

- **Model Performance**: How well different AI models perform
- **Cost Analysis**: Cost per lead for different models
- **Learning Insights**: What the AI has learned from your data
- **Recommendations**: Suggestions for improving results
- **Trend Analysis**: Patterns in your lead discovery

### Models Tab

AI model information:

- **Model Status**: Which models are active and available
- **Usage Statistics**: How often each model is used
- **Performance Metrics**: Accuracy and speed of each model
- **Cost Tracking**: Cost per use for each model

### Costs Tab

Financial tracking:

- **Total Costs**: Overall spending on AI models
- **Cost per Lead**: Average cost to discover one lead
- **Model Costs**: Breakdown by AI model
- **Session Costs**: Cost per discovery session
- **Cost Trends**: How costs change over time

### Lead Discovery Tab

Lead discovery specific analytics:

- **Discovery Metrics**: Leads found, validation rates, quality scores
- **Source Performance**: Which data sources perform best
- **Search Strategy Analysis**: Which strategies find the most leads
- **Quality Trends**: How lead quality changes over time
- **Geographic Analysis**: Lead distribution by location
- **Industry Analysis**: Lead distribution by industry

## API Usage

### Authentication

Currently, the API does not require authentication. In production, you'll need to include API keys in your requests.

### Basic API Usage

#### Discover Leads

```bash
curl -X POST "http://localhost:8000/leads/discover" \
  -H "Content-Type: application/json" \
  -d '{
    "icp_profile": {
      "industry": "technology",
      "company_size": "mid-size",
      "location": "San Francisco, CA"
    },
    "search_parameters": {
      "max_leads": 100,
      "sources": ["web", "social"]
    }
  }'
```

#### Validate Leads

```bash
curl -X POST "http://localhost:8000/leads/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "leads": [
      {
        "company_name": "TechCorp",
        "industry": "technology",
        "company_size": "mid-size"
      }
    ],
    "icp_profile": {
      "industry": "technology",
      "company_size": "mid-size"
    }
  }'
```

#### Get Discovery Sessions

```bash
curl -X GET "http://localhost:8000/leads/sessions"
```

### Python SDK Example

```python
import requests

# Discover leads
response = requests.post('http://localhost:8000/leads/discover', json={
    'icp_profile': {
        'industry': 'technology',
        'company_size': 'mid-size',
        'location': 'San Francisco, CA'
    },
    'search_parameters': {
        'max_leads': 100,
        'sources': ['web', 'social']
    }
})

leads = response.json()['discovered_leads']
print(f"Found {len(leads)} leads")

# Validate leads
validation_response = requests.post('http://localhost:8000/leads/validate', json={
    'leads': leads,
    'icp_profile': {
        'industry': 'technology',
        'company_size': 'mid-size'
    }
})

validated_leads = validation_response.json()['validated_leads']
print(f"Validated {len(validated_leads)} leads")
```

### JavaScript SDK Example

```javascript
// Discover leads
const discoverLeads = async () => {
  const response = await fetch('http://localhost:8000/leads/discover', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      icp_profile: {
        industry: 'technology',
        company_size: 'mid-size',
        location: 'San Francisco, CA'
      },
      search_parameters: {
        max_leads: 100,
        sources: ['web', 'social']
      }
    })
  });

  const data = await response.json();
  console.log(`Found ${data.discovered_leads.length} leads`);
  return data.discovered_leads;
};

// Validate leads
const validateLeads = async (leads) => {
  const response = await fetch('http://localhost:8000/leads/validate', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      leads: leads,
      icp_profile: {
        industry: 'technology',
        company_size: 'mid-size'
      }
    })
  });

  const data = await response.json();
  console.log(`Validated ${data.validated_leads.length} leads`);
  return data.validated_leads;
};
```

## Best Practices

### ICP Profile Creation

1. **Be Specific**: The more specific your ICP, the better the results
2. **Use Real Data**: Base your ICP on your best existing customers
3. **Regular Updates**: Update your ICP as you learn more about your market
4. **Test Different Profiles**: Try variations to see what works best

### Search Parameters

1. **Start Small**: Begin with 100-200 leads to test your setup
2. **Use Multiple Sources**: Combine web, social, and industry sources
3. **Set Realistic Thresholds**: Start with 0.7 validation threshold
4. **Monitor Performance**: Track which sources and strategies work best

### Lead Validation

1. **Review Validation Reasons**: Understand why leads score as they do
2. **Adjust Thresholds**: Fine-tune based on your needs
3. **Manual Review**: Spot-check high-scoring leads for accuracy
4. **Iterate**: Refine your ICP based on validation results

### Data Quality

1. **Regular Cleanup**: Remove duplicate and low-quality leads
2. **Update Information**: Keep lead data current
3. **Verify Sources**: Check that lead information is accurate
4. **Export Regularly**: Download your leads for backup

### Performance Optimization

1. **Batch Processing**: Process leads in batches for better performance
2. **Use Caching**: Enable Redis caching for faster responses
3. **Monitor Resources**: Keep an eye on system performance
4. **Scale Appropriately**: Add more resources as needed

## Troubleshooting

### Common Issues

#### No Leads Found

**Possible Causes:**
- ICP profile too specific
- Search sources not enabled
- Network connectivity issues
- AI model errors

**Solutions:**
- Broaden your ICP criteria
- Enable more data sources
- Check network connection
- Review error logs

#### Low Validation Scores

**Possible Causes:**
- ICP profile doesn't match market reality
- Validation threshold too high
- Poor quality search results
- AI model issues

**Solutions:**
- Adjust ICP profile based on market research
- Lower validation threshold
- Improve search strategies
- Check AI model status

#### Slow Discovery

**Possible Causes:**
- Large number of leads requested
- Deep search depth enabled
- Network latency
- System resource constraints

**Solutions:**
- Reduce max leads per session
- Use medium search depth
- Check network connection
- Increase system resources

#### API Errors

**Possible Causes:**
- Invalid request format
- Missing required fields
- Server errors
- Rate limiting

**Solutions:**
- Check request format
- Include all required fields
- Check server logs
- Implement rate limiting

### Getting Help

1. **Check Logs**: Review application logs for error details
2. **API Documentation**: Consult the API docs for correct usage
3. **Community Support**: Post questions in the community forum
4. **Technical Support**: Contact support for complex issues

### Performance Issues

#### Slow Response Times

1. **Check System Resources**: CPU, memory, disk usage
2. **Review Database Performance**: Query execution times
3. **Monitor Network**: Latency and bandwidth
4. **Optimize Configuration**: Adjust settings for better performance

#### High Memory Usage

1. **Reduce Batch Sizes**: Process fewer leads at once
2. **Enable Caching**: Use Redis for better memory management
3. **Clean Up Data**: Remove old sessions and leads
4. **Scale Horizontally**: Add more servers

#### Database Issues

1. **Check Disk Space**: Ensure sufficient storage
2. **Optimize Queries**: Add indexes for better performance
3. **Monitor Connections**: Check for connection leaks
4. **Backup Regularly**: Maintain database backups

### Error Codes

| Code | Description | Solution |
|------|-------------|----------|
| 400 | Bad Request | Check request format and parameters |
| 404 | Not Found | Verify endpoint URL and parameters |
| 422 | Validation Error | Check required fields and data types |
| 500 | Internal Server Error | Check server logs and contact support |
| 503 | Service Unavailable | Check service status and try again |

### Support Resources

- **Documentation**: Complete API and user documentation
- **Community Forum**: User community for questions and tips
- **Video Tutorials**: Step-by-step video guides
- **Technical Support**: Direct support for complex issues
- **Status Page**: Real-time system status and updates
