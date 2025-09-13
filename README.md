# MilliOutreacher
AI Powered Outreach Engine with Advanced Lead Discovery

## Overview

MilliOutreacher is a comprehensive AI-powered outreach platform that combines intelligent lead discovery, advanced ICP (Ideal Customer Profile) generation, and automated outreach capabilities. The platform leverages cutting-edge AI models including GPT-5 for sophisticated lead generation and validation.

## Key Features

### 🎯 Lead Discovery
- **Multi-Source Search**: Web search, social media, and industry databases
- **GPT-5 Powered**: Advanced AI-driven lead identification and ranking
- **Smart Validation**: Automated lead scoring against ICP criteria
- **Real-time Analytics**: Comprehensive metrics and performance tracking

### 🧠 AI-Powered ICP Generation
- **Advanced Profiling**: Deep analysis of target customer characteristics
- **Dynamic Adaptation**: Learning from campaign performance
- **Multi-Dimensional Scoring**: Industry, size, location, technology stack, and more

### 📊 Intelligent Analytics
- **Performance Monitoring**: Real-time tracking of discovery and validation metrics
- **Quality Insights**: Lead quality distribution and trend analysis
- **Cost Optimization**: AI model usage and cost tracking
- **Learning Analytics**: Continuous improvement through performance data

### 🔧 Technical Architecture
- **Modular Design**: Scalable, maintainable codebase
- **API-First**: RESTful APIs for all functionality
- **Database Integration**: SQLite with SQLAlchemy ORM
- **Monitoring**: Comprehensive logging and metrics collection

## Quick Start

### Prerequisites
- Python 3.10+
- OpenAI API key
- Redis (for caching and metrics)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd MilliOutreacher
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. Initialize database:
```bash
python setup_database.py
```

6. Run the application:
```bash
python src/main.py
```

## Lead Discovery Workflow

### 1. ICP Profile Creation
Create detailed Ideal Customer Profiles with:
- Industry and company size
- Geographic location
- Decision maker roles
- Technology stack
- Pain points and challenges
- Budget and revenue ranges

### 2. Search Strategy Generation
AI automatically generates search strategies:
- Web search queries
- Social media search terms
- Industry database searches
- Custom prompts based on ICP

### 3. Multi-Source Lead Discovery
- **Web Search**: DuckDuckGo integration for company discovery
- **Social Media**: LinkedIn, Twitter, Facebook profile scraping
- **Industry Databases**: Specialized B2B database searches
- **GPT-5 Analysis**: Advanced AI processing of search results

### 4. Lead Validation & Scoring
- Automated validation against ICP criteria
- Quality scoring (0-1 scale)
- Confidence metrics
- Validation reasoning and suggestions

### 5. Results & Analytics
- Comprehensive lead reports
- Quality distribution analysis
- Performance metrics
- Continuous learning insights

## API Endpoints

### Lead Discovery
- `POST /leads/discover` - Discover leads using ICP profile
- `POST /leads/validate` - Validate discovered leads
- `GET /leads/sessions` - Get discovery sessions
- `GET /leads/sessions/{id}` - Get specific session details
- `GET /leads/sessions/{id}/leads` - Get session leads
- `GET /leads/sessions/{id}/metrics` - Get session metrics

### Data Sources
- `GET /leads/data-sources` - Get available data sources
- `POST /leads/data-sources` - Create new data source

### Analytics
- `GET /analytics/overview` - Get overview analytics
- `GET /analytics/performance` - Get performance metrics
- `GET /analytics/learning` - Get learning insights

## Configuration

### Environment Variables
```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
GPT5_MODEL_NAME=gpt-5

# Lead Discovery Settings
LEAD_DISCOVERY_ENABLED=True
MAX_LEADS_PER_SESSION=1000
LEAD_VALIDATION_THRESHOLD=0.7
DISCOVERY_TIMEOUT=300

# Web Search Settings
WEB_SEARCH_ENABLED=True
SOCIAL_MEDIA_ENABLED=True
MAX_CONCURRENT_SEARCHES=5

# Database
DATABASE_URL=sqlite:///data/leads.db

# Redis
REDIS_URL=redis://localhost:6379
```

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python run_lead_discovery_tests.py all

# Run with coverage
python run_lead_discovery_tests.py coverage

# Run specific test
python run_lead_discovery_tests.py test:test_lead_discovery_agent.py
```

## Monitoring & Analytics

### Dashboard
Access the Streamlit dashboard at `http://localhost:8501` for:
- Real-time lead discovery metrics
- Quality distribution analysis
- Performance trends
- Cost tracking
- Learning insights

### Metrics Tracked
- Lead discovery sessions
- Total leads discovered
- Validation rates
- Quality distribution
- Search strategy effectiveness
- Data source performance
- AI model usage and costs

## Architecture

### Core Components
- **LeadDiscoveryAgent**: Orchestrates the discovery process
- **ICPPromptGenerator**: Generates search strategies
- **MultiSourceLeadSearcher**: Executes multi-source searches
- **LeadValidationAgent**: Validates and scores leads
- **AIOrchestrator**: Manages workflows and coordination

### Data Sources
- **WebSearchEngine**: DuckDuckGo integration
- **SocialMediaScraper**: LinkedIn, Twitter, Facebook
- **IndustryDatabases**: B2B database integrations

### AI Models
- **GPT-5**: Primary model for lead discovery and validation
- **GPT-4**: Fallback and specialized tasks
- **Claude**: Alternative model for specific use cases

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation in the `docs/` folder
- Review the implementation checklist in `LEAD_DISCOVERY_IMPLEMENTATION_CHECKLIST.md`
