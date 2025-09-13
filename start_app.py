#!/usr/bin/env python3
"""
Startup script for MilliOutreacher AI Agent
Runs both the FastAPI server and Streamlit application
"""
import subprocess
import sys
import time
import os
import signal
import threading
from pathlib import Path

def start_api_server():
    """Start the FastAPI server in a separate process"""
    print("🚀 Starting FastAPI server on port 8000...")
    try:
        # Change to src directory and run the API server
        os.chdir("src")
        process = subprocess.Popen([
            sys.executable, "api_server.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Check if the server started successfully
        if process.poll() is None:
            print("✅ FastAPI server started successfully")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Failed to start FastAPI server: {stderr.decode()}")
            return None
            
    except Exception as e:
        print(f"❌ Error starting FastAPI server: {e}")
        return None

def start_streamlit_app():
    """Start the Streamlit application"""
    print("🚀 Starting Streamlit application...")
    try:
        # Change back to project root
        os.chdir("..")
        
        # Start Streamlit
        process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "src/main.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
        
        print("✅ Streamlit application started successfully")
        print("🌐 Streamlit app: http://localhost:8501")
        print("🔗 API docs: http://localhost:8000/docs")
        print("\nPress Ctrl+C to stop both services")
        
        return process
        
    except Exception as e:
        print(f"❌ Error starting Streamlit app: {e}")
        return None

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n🛑 Shutting down services...")
    sys.exit(0)

def main():
    """Main startup function"""
    print("🤖 MilliOutreacher AI Agent Startup")
    print("=" * 50)
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    # Ensure we're in the project directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Start API server
    api_process = start_api_server()
    if not api_process:
        print("❌ Cannot start Streamlit without API server")
        sys.exit(1)
    
    # Start Streamlit app
    streamlit_process = start_streamlit_app()
    if not streamlit_process:
        print("❌ Failed to start Streamlit application")
        api_process.terminate()
        sys.exit(1)
    
    try:
        # Wait for both processes
        while True:
            # Check if API server is still running
            if api_process.poll() is not None:
                print("❌ API server stopped unexpectedly")
                break
                
            # Check if Streamlit is still running
            if streamlit_process.poll() is not None:
                print("❌ Streamlit app stopped unexpectedly")
                break
                
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        # Clean up processes
        if api_process and api_process.poll() is None:
            api_process.terminate()
            print("✅ API server stopped")
            
        if streamlit_process and streamlit_process.poll() is None:
            streamlit_process.terminate()
            print("✅ Streamlit app stopped")

if __name__ == "__main__":
    main()
