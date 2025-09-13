# MilliOutreacher - Clean Minimal Version

A simplified AI-powered outreach automation tool for SMBs, focused on core functionality.

## 🚀 Quick Start

```bash
# Activate virtual environment
source venv/bin/activate

# Start the application
streamlit run src/main.py
```

## 📋 Core Features

### ✅ What's Included (Minimal Working Base)

1. **Dashboard** - Overview and quick actions
2. **ICP Builder** - Create Ideal Customer Profiles
3. **Lead Management** - Import, view, and manage leads
4. **AI Lead Analysis** - Basic lead scoring and analysis

### 🗑️ What Was Removed

- Database verification tools
- Complex AI features and suggestions
- Analytics dashboard
- Campaign management (placeholder)
- Settings page (placeholder)
- Debug modes and complex error reporting
- Test scripts and development files
- Advanced lead scoring charts
- ICP comparison features

## 🏗️ Project Structure

```
src/
├── main.py                 # Streamlit app entry point
├── config/
│   └── settings.py         # Configuration management
├── core/
│   ├── icp_service.py      # ICP profile management
│   └── ai_icp_service.py   # Basic AI features
├── data/
│   ├── database.py         # Database operations
│   └── models.py           # Data models
├── ui/
│   └── components/         # Streamlit components
│       ├── icp_wizard.py   # Simplified ICP builder
│       ├── lead_management.py  # Lead management
│       └── ai_lead_analysis.py # Basic AI analysis
└── utils/
    ├── helpers.py          # Utility functions
    ├── validators.py       # Input validation
    ├── auth.py             # Authentication
    └── logging_config.py   # Logging configuration
```

## 🎯 Core Workflow

1. **Create ICP Profile** - Define your ideal customer characteristics
2. **Import Leads** - Upload CSV files with lead data
3. **Score Leads** - Match leads against your ICP profile
4. **Analyze Results** - Review scored leads and take action

## 🔧 Configuration

The application uses default development values. For production, create a `.env` file with:

```bash
# Required for production
OPENAI_API_KEY=your_actual_openai_key
APP_SECRET_KEY=your_secure_secret_key
ENCRYPTION_KEY=your_secure_encryption_key
```

## 📊 Database

- **SQLite database** - `data/leads.db`
- **Tables**: Users, ICP Profiles, Leads
- **Auto-initialized** on first run

## 🌐 Access

Once started, the application will be available at:
- **URL**: http://localhost:8501
- **Features**: Dashboard, ICP Builder, Lead Management, AI Lead Analysis

## 🧪 Testing

Basic functionality testing:
```bash
python -c "from src.core.icp_service import icp_service; print('ICP Service loaded successfully')"
```

## 📝 Notes

This is a minimal working base focused on core functionality. The application provides:
- Clean, simple interface
- Essential ICP building features
- Basic lead management
- Simple AI-powered analysis
- No complex debugging tools or advanced features

Perfect for rapid prototyping and validation of core concepts.
