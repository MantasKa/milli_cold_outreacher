#!/bin/bash
# Startup script for MilliOutreacher AI Outreach Engine

echo "🚀 Starting MilliOutreacher AI Outreach Engine..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run the setup first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if all dependencies are installed
echo "📦 Checking dependencies..."
python -c "import streamlit, pydantic, sqlalchemy; print('✅ All dependencies are installed')" 2>/dev/null || {
    echo "❌ Missing dependencies. Installing..."
    pip install -r requirements.txt
}

# Start the application
echo "🌐 Starting Streamlit application..."
echo "📍 Application will be available at: http://localhost:8501"
echo "🛑 Press Ctrl+C to stop the application"
echo ""

streamlit run src/main.py --server.port 8501
