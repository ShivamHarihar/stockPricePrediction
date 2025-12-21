#!/usr/bin/env python3
"""
Simple HTTP server for the StockAI Predictor website
Runs without requiring the Flask API backend
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import os

PORT = 8080

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(os.path.abspath(__file__)), **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def log_message(self, format, *args):
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def open_browser():
    """Open browser after a short delay"""
    time.sleep(1.5)
    webbrowser.open(f'http://localhost:{PORT}')

if __name__ == "__main__":
    Handler = MyHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print("=" * 60)
        print("🚀 StockAI Predictor Website Server")
        print("=" * 60)
        print(f"📊 Server running at: http://localhost:{PORT}")
        print(f"📁 Serving from: {os.path.dirname(os.path.abspath(__file__))}")
        print("=" * 60)
        print("⚠️  Note: This is a static server. API features require Flask backend.")
        print("💡 Tip: Open index.html to view the website interface")
        print("=" * 60)
        print("Press Ctrl+C to stop the server\n")
        
        # Open browser in a separate thread
        threading.Thread(target=open_browser, daemon=True).start()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n🛑 Shutting down server...")
            print("👋 Goodbye!")
