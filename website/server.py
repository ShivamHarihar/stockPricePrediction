#!/usr/bin/env python3
"""
Simple HTTP server to serve the StockAI Predictor website
Integrates with the Flask API for stock predictions
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import requests
import json
from urllib.parse import urlparse, parse_qs
import os

class StockAIHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler for the StockAI Predictor website"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(os.path.abspath(__file__)), **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        # API proxy endpoints
        if parsed_path.path.startswith('/api/'):
            self.handle_api_proxy(parsed_path)
            return
        
        # Serve static files
        super().do_GET()
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        
        # API proxy endpoints
        if parsed_path.path.startswith('/api/'):
            self.handle_api_proxy(parsed_path, method='POST')
            return
        
        # Default to 404 for other POST requests
        self.send_error(404, "Not Found")
    
    def handle_api_proxy(self, parsed_path, method='GET'):
        """Proxy API requests to the Flask backend"""
        try:
            # Flask API URL
            flask_url = f"http://127.0.0.1:5000{parsed_path.path}"
            
            if method == 'GET':
                # Forward query parameters
                if parsed_path.query:
                    flask_url += f"?{parsed_path.query}"
                
                response = requests.get(flask_url, timeout=10)
            else:
                # POST request
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                
                headers = {
                    'Content-Type': self.headers.get('Content-Type', 'application/json')
                }
                
                response = requests.post(flask_url, data=post_data, headers=headers, timeout=10)
            
            # Forward response
            self.send_response(response.status_code)
            
            # Forward headers
            for header, value in response.headers.items():
                if header.lower() not in ['content-encoding', 'content-length', 'transfer-encoding']:
                    self.send_header(header, value)
            
            self.end_headers()
            self.wfile.write(response.content)
            
        except requests.exceptions.ConnectionError:
            self.send_error(503, "Service Unavailable - Flask API not running")
        except requests.exceptions.Timeout:
            self.send_error(504, "Gateway Timeout")
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def end_headers(self):
        """Add CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def log_message(self, format, *args):
        """Custom log format"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def check_flask_api():
    """Check if Flask API is running"""
    try:
        response = requests.get('http://127.0.0.1:5000/api/health', timeout=5)
        return response.status_code == 200
    except:
        return False

def wait_for_flask_api():
    """Wait for Flask API to be available"""
    print("Waiting for Flask API to be available...")
    while not check_flask_api():
        time.sleep(2)
    print("Flask API is ready!")

def start_website_server(port=8080):
    """Start the website server"""
    # Wait for Flask API
    wait_for_flask_api()
    
    # Start HTTP server
    with socketserver.TCPServer(("", port), StockAIHandler) as httpd:
        print(f"StockAI Predictor Website Server")
        print(f"Server running at http://localhost:{port}")
        print(f"Flask API proxy: http://127.0.0.1:5000")
        print("Press Ctrl+C to stop the server")
        
        try:
            # Open browser
            threading.Timer(1.0, lambda: webbrowser.open(f'http://localhost:{port}')).start()
            
            # Start server
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            httpd.shutdown()

if __name__ == "__main__":
    import sys
    
    # Get port from command line argument
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number. Using default port 8080.")
    
    start_website_server(port)







