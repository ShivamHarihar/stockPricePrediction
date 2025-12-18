#!/usr/bin/env python3
"""
Startup script for StockAI Predictor Website
Starts both Flask API and Website server
"""

import subprocess
import sys
import time
import threading
import webbrowser
import requests
import os
from pathlib import Path

def check_port(port):
    """Check if a port is available"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) != 0

def wait_for_service(url, timeout=60):
    """Wait for a service to be available"""
    print(f"Waiting for service at {url}...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"Service is ready at {url}")
                return True
        except:
            pass
        time.sleep(2)
    
    print(f"Service at {url} did not start within {timeout} seconds")
    return False

def start_flask_api():
    """Start the Flask API server"""
    print("🚀 Starting Flask API server...")
    
    # Check if app.py exists
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found. Please run this script from the project root directory.")
        return False
    
    try:
        # Start Flask app
        process = subprocess.Popen([
            sys.executable, 'app.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait for Flask to start
        if wait_for_service('http://127.0.0.1:5000/api/health', timeout=60):
            print("✅ Flask API server started successfully")
            return process
        else:
            print("❌ Failed to start Flask API server")
            process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Error starting Flask API: {e}")
        return False

def start_website_server():
    """Start the website server"""
    print("🌐 Starting Website server...")
    
    # Check if website directory exists
    website_dir = Path('website')
    if not website_dir.exists():
        print("❌ Error: website directory not found.")
        return False
    
    try:
        # Change to website directory
        os.chdir(website_dir)
        
        # Start website server
        process = subprocess.Popen([
            sys.executable, 'server.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait for website to start
        if wait_for_service('http://localhost:8080', timeout=30):
            print("✅ Website server started successfully")
            return process
        else:
            print("❌ Failed to start Website server")
            process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Error starting Website server: {e}")
        return False

def main():
    """Main function to start both servers"""
    print("🎯 StockAI Predictor - Starting Complete System")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: Please run this script from the project root directory")
        print("   (where app.py is located)")
        sys.exit(1)
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Virtual environment not detected")
        print("   It's recommended to activate your virtual environment first")
        print("   Run: venv\\Scripts\\activate (Windows) or source venv/bin/activate (Linux/Mac)")
        print()
    
    flask_process = None
    website_process = None
    
    try:
        # Start Flask API
        flask_process = start_flask_api()
        if not flask_process:
            print("❌ Failed to start Flask API. Exiting.")
            sys.exit(1)
        
        # Start Website server
        website_process = start_website_server()
        if not website_process:
            print("❌ Failed to start Website server. Exiting.")
            flask_process.terminate()
            sys.exit(1)
        
        print("\n🎉 Both servers are running successfully!")
        print("=" * 50)
        print("📊 Flask API: http://127.0.0.1:5000")
        print("🌐 Website: http://localhost:8080")
        print("📱 API Health: http://127.0.0.1:5000/api/health")
        print("=" * 50)
        print("Press Ctrl+C to stop both servers")
        
        # Open browser
        time.sleep(2)
        webbrowser.open('http://localhost:8080')
        
        # Keep running until interrupted
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if flask_process.poll() is not None:
                print("❌ Flask API server stopped unexpectedly")
                break
            
            if website_process.poll() is not None:
                print("❌ Website server stopped unexpectedly")
                break
                
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
        
    finally:
        # Clean up processes
        if flask_process:
            flask_process.terminate()
            print("✅ Flask API server stopped")
        
        if website_process:
            website_process.terminate()
            print("✅ Website server stopped")
        
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()







