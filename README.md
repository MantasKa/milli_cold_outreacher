# AI Outreach Engine

**All-in-one AI outreach automation for SMBs**

Find the right leads, write the right message, send at the right time, and book calls automatically.

## 🚀 Features

- **ICP Builder**: Define your Ideal Customer Profile with a simple wizard
- **Lead Management**: Import, enrich, and manage your lead database
- **AI Email Generation**: Create personalized outreach messages with AI
- **Email Integration**: Send emails through Gmail and Outlook
- **Reply Classification**: Automatically categorize responses
- **Calendar Integration**: Book meetings automatically
- **Analytics**: Track performance and optimize results

## 🛠️ Tech Stack

- **Frontend**: Streamlit for rapid prototyping
- **Backend**: Python
- **AI/ML**: OpenAI API, LangChain
- **Database**: SQLite/PostgreSQL
- **Integrations**: Email APIs, CRM APIs, Calendar APIs

## 📋 Prerequisites

- Python 3.9+
- OpenAI API key
- Email service credentials (Gmail/Outlook)

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd MilliOutreacher
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your API keys and configuration
   ```

4. **Run the application**
   ```bash
   streamlit run src/main.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration
DATABASE_URL=sqlite:///data/leads.db

# Email Service Configuration
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
OUTLOOK_CLIENT_ID=your_outlook_client_id
OUTLOOK_CLIENT_SECRET=your_outlook_client_secret

# Lead Enrichment APIs
APOLLO_API_KEY=your_apollo_api_key
CLEARBIT_API_KEY=your_clearbit_api_key

# Application Configuration
APP_SECRET_KEY=your_secret_key_for_sessions
DEBUG=False
LOG_LEVEL=INFO
```

## 📁 Project Structure

```
src/
├── main.py                 # Streamlit app entry point
├── config/
│   └── settings.py         # Configuration management
├── core/
│   ├── lead_finder.py      # Lead discovery logic
│   ├── message_generator.py # AI message generation
│   ├── scheduler.py        # Timing optimization
│   └── booking_engine.py   # Call booking automation
├── data/
│   ├── database.py         # Database operations
│   └── models.py           # Data models
├── integrations/
│   ├── email_service.py    # Email sending
│   ├── crm_integration.py  # CRM connections
│   └── calendar_api.py     # Calendar booking
├── ui/
│   ├── components/         # Reusable Streamlit components
│   └── pages/              # Multi-page Streamlit app
└── utils/
    ├── helpers.py          # Utility functions
    ├── validators.py       # Input validation
    ├── auth.py             # Authentication
    └── logging_config.py   # Logging configuration
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run specific test file
pytest tests/test_utils.py
```

## 📊 Development Roadmap

### Phase 1 – MVP (3–4 months)
- [x] Project setup and authentication
- [ ] ICP Builder Wizard
- [ ] Lead Management with CSV import
- [ ] AI Email Generator
- [ ] Email Integration
- [ ] Reply Classification
- [ ] Calendar Integration

### Phase 2 – Expansion (6–9 months)
- [ ] LinkedIn Integration
- [ ] Multi-channel Sequences
- [ ] Smart Sequencing Agent
- [ ] Advanced Dashboard
- [ ] CRM Integration

### Phase 3 – Differentiation (12+ months)
- [ ] AI Lead Hunter Agent
- [ ] Reverse IP Tracking
- [ ] Hyper-personalization
- [ ] Compliance Layer
- [ ] Marketplace for Lead Sources

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, email support@millioutreacher.com or join our Slack channel.

## 🙏 Acknowledgments

- OpenAI for the GPT models
- Streamlit for the amazing framework
- The open-source community for inspiration
