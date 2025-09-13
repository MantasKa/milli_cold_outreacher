# MilliOutreacher API Documentation

## Overview

The MilliOutreacher API provides comprehensive endpoints for lead discovery, validation, and analytics. All endpoints return JSON responses and follow RESTful conventions.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement proper authentication mechanisms.

## Response Format

All API responses follow this format:

```json
{
  "status": "success|error",
  "data": {...},
  "message": "Optional message",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Lead Discovery Endpoints

### POST /leads/discover

Discover leads using an ICP profile and search parameters.

**Request Body:**
```json
{
  "icp_profile": {
    "id": 1,
    "industry": "technology",
    "company_size": "mid-size",
    "location": "San Francisco, CA",
    "decision_makers": ["CTO", "VP Engineering"],
    "pain_points": ["scaling challenges", "technical debt"],
    "technology_stack": ["Python", "AWS", "Docker"],
    "budget_range": "mid-market",
    "revenue_range": "10M-50M",
    "growth_stage": "growth"
  },
  "search_parameters": {
    "max_leads": 100,
    "search_depth": "medium",
    "sources": ["web", "social"],
    "validation_threshold": 0.7,
    "industry_focus": "technology",
    "location_focus": "San Francisco, CA",
    "company_size_focus": "mid-size",
    "technology_focus": ["Python", "AWS"],
    "pain_point_focus": ["scaling challenges"]
  }
}
```

**Response:**
```json
{
  "status": "completed",
  "discovered_leads": [
    {
      "company_name": "TechCorp",
      "industry": "technology",
      "company_size": "mid-size",
      "location": "San Francisco, CA",
      "website": "https://techcorp.com",
      "source": "web",
      "validation_score": 0.9,
      "is_validated": true,
      "validation_reasons": ["Matches industry", "Matches company size"],
      "confidence": 0.95
    }
  ],
  "search_strategies": {
    "web": ["Find mid-size tech companies", "Search for SaaS companies"],
    "social": ["Find CTOs on LinkedIn", "Search for VP Engineering"],
    "industry": ["Search tech industry databases"]
  },
  "sources_used": ["web", "social"],
  "total_leads_found": 1,
  "high_quality_leads": 1,
  "validation_metrics": {
    "total_leads": 1,
    "validated_leads": 1,
    "validation_rate": 1.0,
    "average_score": 0.9,
    "high_quality_leads": 1,
    "medium_quality_leads": 0,
    "low_quality_leads": 0
  },
  "discovery_time": 30.5,
  "quality_distribution": {
    "high_quality": 1,
    "medium_quality": 0,
    "low_quality": 0
  },
  "session_id": "1"
}
```

### POST /leads/validate

Validate discovered leads against ICP criteria.

**Request Body:**
```json
{
  "leads": [
    {
      "company_name": "TechCorp",
      "industry": "technology",
      "company_size": "mid-size",
      "location": "San Francisco, CA",
      "website": "https://techcorp.com",
      "source": "web"
    }
  ],
  "icp_profile": {
    "id": 1,
    "industry": "technology",
    "company_size": "mid-size",
    "location": "San Francisco, CA",
    "decision_makers": ["CTO", "VP Engineering"],
    "pain_points": ["scaling challenges", "technical debt"],
    "technology_stack": ["Python", "AWS", "Docker"],
    "budget_range": "mid-market"
  }
}
```

**Response:**
```json
{
  "status": "completed",
  "validated_leads": [
    {
      "company_name": "TechCorp",
      "industry": "technology",
      "company_size": "mid-size",
      "location": "San Francisco, CA",
      "website": "https://techcorp.com",
      "source": "web",
      "validation_score": 0.9,
      "is_validated": true,
      "validation_reasons": ["Matches industry", "Matches company size"],
      "confidence": 0.95
    }
  ],
  "validation_metrics": {
    "total_leads": 1,
    "validated_leads": 1,
    "validation_rate": 1.0,
    "average_score": 0.9,
    "high_quality_leads": 1,
    "medium_quality_leads": 0,
    "low_quality_leads": 0
  },
  "validation_issues": [],
  "suggestions": [
    "All leads match the ICP criteria well",
    "Consider expanding search to find more leads"
  ],
  "improvements": [
    "Try different search terms",
    "Include more data sources"
  ],
  "next_steps": [
    "Contact the validated leads",
    "Set up follow-up campaigns"
  ]
}
```

### GET /leads/sessions

Get all discovery sessions.

**Response:**
```json
[
  {
    "id": 1,
    "icp_profile_id": 1,
    "search_parameters": {
      "max_leads": 100,
      "search_depth": "medium",
      "sources": ["web", "social"],
      "validation_threshold": 0.7
    },
    "leads_found": 50,
    "leads_validated": 35,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### GET /leads/sessions/{session_id}

Get specific discovery session details.

**Response:**
```json
{
  "session": {
    "id": 1,
    "icp_profile_id": 1,
    "search_parameters": {
      "max_leads": 100,
      "search_depth": "medium",
      "sources": ["web", "social"],
      "validation_threshold": 0.7
    },
    "leads_found": 50,
    "leads_validated": 35,
    "created_at": "2024-01-01T00:00:00Z"
  },
  "leads": [
    {
      "id": 1,
      "company_name": "TechCorp",
      "source": "web",
      "validation_score": 0.9,
      "is_validated": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "metrics": {
    "total_leads": 50,
    "validated_leads": 35,
    "validation_rate": 0.7,
    "average_score": 0.8
  }
}
```

### GET /leads/sessions/{session_id}/leads

Get leads for a specific discovery session.

**Response:**
```json
[
  {
    "id": 1,
    "company_name": "TechCorp",
    "source": "web",
    "validation_score": 0.9,
    "is_validated": true,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### GET /leads/sessions/{session_id}/metrics

Get metrics for a specific discovery session.

**Response:**
```json
{
  "total_leads": 50,
  "validated_leads": 35,
  "validation_rate": 0.7,
  "average_score": 0.8,
  "high_quality_leads": 20,
  "medium_quality_leads": 15,
  "low_quality_leads": 15
}
```

## Data Sources Endpoints

### GET /leads/data-sources

Get available data sources.

**Response:**
```json
[
  {
    "id": 1,
    "name": "web_search",
    "type": "web",
    "is_active": true,
    "last_used": "2024-01-01T00:00:00Z"
  },
  {
    "id": 2,
    "name": "linkedin",
    "type": "social",
    "is_active": true,
    "last_used": "2024-01-01T00:00:00Z"
  }
]
```

### POST /leads/data-sources

Create a new data source.

**Request Body:**
```json
{
  "name": "twitter",
  "type": "social",
  "is_active": true
}
```

**Response:**
```json
{
  "id": 3,
  "name": "twitter",
  "type": "social",
  "is_active": true,
  "last_used": null
}
```

## Analytics Endpoints

### GET /analytics/overview

Get overview analytics.

**Response:**
```json
{
  "total_sessions": 100,
  "total_leads_discovered": 5000,
  "total_leads_validated": 3500,
  "average_validation_rate": 0.7,
  "average_discovery_time": 45.5,
  "top_industries": [
    {"industry": "technology", "count": 2000},
    {"industry": "finance", "count": 1500}
  ],
  "top_locations": [
    {"location": "San Francisco, CA", "count": 1000},
    {"location": "New York, NY", "count": 800}
  ]
}
```

### GET /analytics/performance

Get performance metrics.

**Response:**
```json
{
  "lead_discovery_sessions": 100,
  "leads_discovered_total": 5000,
  "leads_validated_total": 3500,
  "lead_validation_rate": 0.7,
  "average_discovery_time": 45.5,
  "search_strategies_generated": 300,
  "data_sources_used": 5,
  "lead_quality_distribution": {
    "high_quality": 2000,
    "medium_quality": 1500,
    "low_quality": 1000
  }
}
```

### GET /analytics/learning

Get learning insights.

**Response:**
```json
{
  "model_performance": {
    "gpt5": {
      "accuracy": 0.92,
      "cost_per_lead": 0.05,
      "usage_count": 1000
    },
    "gpt4": {
      "accuracy": 0.88,
      "cost_per_lead": 0.03,
      "usage_count": 500
    }
  },
  "learning_insights": [
    "Technology companies in San Francisco have higher validation rates",
    "Mid-size companies show better engagement with outreach campaigns"
  ],
  "recommendations": [
    "Focus on technology industry for better results",
    "Consider expanding to Austin, TX market"
  ]
}
```

## Error Responses

### 400 Bad Request
```json
{
  "status": "error",
  "error": "Invalid request parameters",
  "details": "max_leads must be between 1 and 1000"
}
```

### 404 Not Found
```json
{
  "status": "error",
  "error": "Session not found",
  "details": "Session with ID 999 does not exist"
}
```

### 500 Internal Server Error
```json
{
  "status": "error",
  "error": "Internal server error",
  "details": "Database connection failed"
}
```

## Rate Limiting

Currently, there are no rate limits implemented. In production, implement appropriate rate limiting based on your needs.

## SDK Examples

### Python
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
```

### JavaScript
```javascript
// Discover leads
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
const leads = data.discovered_leads;
```

## Webhooks

Currently, webhooks are not implemented. Future versions will include webhook support for real-time notifications.

## Changelog

### Version 1.0.0
- Initial release
- Lead discovery endpoints
- Lead validation endpoints
- Analytics endpoints
- Data source management
