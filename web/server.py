#!/usr/bin/env python3
"""
Local Development Server for 3D Website

This script provides a simple HTTP server with CORS support
for local development of the 3D website.
"""

import http.server
import socketserver
import os
import sys
from urllib.parse import urlparse
import json
import time

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom request handler with CORS support and enhanced features."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(__file__), **kwargs)
    
    def end_headers(self):
        """Add CORS headers to all responses."""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()
    
    def do_OPTIONS(self):
        """Handle preflight requests."""
        self.send_response(200)
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests with custom routing."""
        parsed_path = urlparse(self.path)
        
        # Serve index.html for root path
        if parsed_path.path == '/':
            self.path = '/index.html'
        
        # API endpoint for real-time data
        elif parsed_path.path == '/api/data':
            self.serve_api_data()
            return
        
        # Health check endpoint
        elif parsed_path.path == '/api/health':
            self.serve_health_check()
            return
        
        # Static files
        super().do_GET()
    
    def serve_api_data(self):
        """Serve simulated real-time data for charts."""
        data = {
            'timestamp': int(time.time()),
            'products': {
                'total': 1500 + int(time.time() % 100),
                'categories': {
                    'Electronics': 35 + int(time.time() % 10),
                    'Industrial': 25 + int(time.time() % 8),
                    'Textiles': 20 + int(time.time() % 6),
                    'Chemicals': 12 + int(time.time() % 4),
                    'Food': 8 + int(time.time() % 3)
                },
                'prices': [
                    120 + int(time.time() % 20),
                    450 + int(time.time() % 30),
                    280 + int(time.time() % 25),
                    150 + int(time.time() % 15),
                    80 + int(time.time() % 10)
                ],
                'trends': [
                    120 + int(time.time() % 50),
                    190 + int(time.time() % 40),
                    300 + int(time.time() % 60),
                    500 + int(time.time() % 80),
                    420 + int(time.time() % 70),
                    580 + int(time.time() % 90)
                ],
                'geographic': {
                    'Mumbai': 85 + int(time.time() % 15),
                    'Delhi': 72 + int(time.time() % 12),
                    'Bangalore': 68 + int(time.time() % 10),
                    'Chennai': 45 + int(time.time() % 8),
                    'Kolkata': 38 + int(time.time() % 6),
                    'Pune': 52 + int(time.time() % 9)
                }
            },
            'performance': {
                'cpu_usage': 25 + int(time.time() % 30),
                'memory_usage': 60 + int(time.time() % 20),
                'response_time': 50 + int(time.time() % 100)
            }
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def serve_health_check(self):
        """Serve health check endpoint."""
        health = {
            'status': 'healthy',
            'timestamp': int(time.time()),
            'server': 'Python HTTP Server',
            'version': '1.0.0',
            'uptime': int(time.time()) - self.server.start_time
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(health, indent=2).encode())
    
    def log_message(self, format, *args):
        """Custom logging with colors and timestamps."""
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {format % args}")


def start_server(port=8000, host='localhost'):
    """Start the development server."""
    
    # Check if port is available
    try:
        with socketserver.TCPServer((host, 0), None) as s:
            available_port = s.server_address[1]
    except:
        available_port = port
    
    # Create server
    handler = CustomHTTPRequestHandler
    
    try:
        with socketserver.TCPServer((host, port), handler) as httpd:
            # Store start time for health check
            httpd.start_time = int(time.time())
            
            print("=" * 60)
            print("3D Data Engineering Website - Development Server")
            print("=" * 60)
            print(f"Server running at: http://{host}:{port}")
            print(f"Local access: http://localhost:{port}")
            print(f"Network access: http://{get_local_ip()}:{port}")
            print()
            print("Available endpoints:")
            print(f"  http://{host}:{port}/ - Main website")
            print(f"  http://{host}:{port}/api/data - Real-time data API")
            print(f"  http://{host}:{port}/api/health - Health check")
            print()
            print("Press Ctrl+C to stop the server")
            print("=" * 60)
            
            # Open browser automatically
            import webbrowser
            webbrowser.open(f'http://{host}:{port}')
            
            # Start server
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"Port {port} is already in use. Trying port {port + 1}...")
            start_server(port + 1, host)
        else:
            print(f"Error starting server: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


def get_local_ip():
    """Get local IP address for network access."""
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Development server for 3D Data Engineering website"
    )
    parser.add_argument(
        '--port', '-p',
        type=int,
        default=8000,
        help='Port to run the server on (default: 8000)'
    )
    parser.add_argument(
        '--host', '-H',
        type=str,
        default='localhost',
        help='Host to bind the server to (default: localhost)'
    )
    parser.add_argument(
        '--no-browser',
        action='store_true',
        help='Do not open browser automatically'
    )
    
    args = parser.parse_args()
    
    # Override browser opening if requested
    if args.no_browser:
        import webbrowser
        webbrowser.open = lambda url: None
    
    # Start server
    start_server(args.port, args.host)


if __name__ == "__main__":
    main()
