import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import threading

import config
import mqtt_handler
import logger

class Handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        
        if parsed.path == "/api/rooms":
            payload = self._build_rooms_payload()
            self._send_json(payload)
        
        elif parsed.path == "/api/history":
            all_sessions = logger.get_all_sessions()
            self._send_json(all_sessions)
        
        elif parsed.path == "/api/sessions":
            # Default to today
            query = parse_qs(parsed.query)
            date = query.get('date', [datetime.now().strftime("%Y-%m-%d")])[0]
            sessions = logger.get_sessions(date)
            self._send_json(sessions)
        
        else:
            self.send_error(404, "Endpoint not found")

    def _build_rooms_payload(self):
        with mqtt_handler._lock:
            # Sort rooms numerically for consistency
            rooms_list = [mqtt_handler.room_state[rid] for rid in config.ROOMS]
            sessions_list = list(mqtt_handler.completed_sessions)
        
        return {
            "rooms": rooms_list,
            "sessions": sessions_list
        }

    def _send_json(self, payload):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self._cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode('utf-8'))

    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def log_message(self, format, *args):
        # Suppress standard logging to keep console clean
        pass

def start():
    server_address = (config.HTTP_HOST, config.HTTP_PORT)
    httpd = HTTPServer(server_address, Handler)
    
    # Start in a daemon thread so it doesn't block main.py
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd
