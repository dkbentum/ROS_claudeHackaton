import os
import json
import threading

LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

_lock = threading.Lock()

def log_session(session):
    date = session.get('date')
    path = os.path.join(LOG_DIR, f"{date}.json")
    
    with _lock:
        records = _read_file(path)
        records.append(session)
        _write_file(path, records)

def get_sessions(date):
    path = os.path.join(LOG_DIR, f"{date}.json")
    with _lock:
        return _read_file(path)

def get_all_sessions():
    """Reads all JSON files in the logs directory and returns a combined list."""
    all_sessions = []
    with _lock:
        files = [f for f in os.listdir(LOG_DIR) if f.endswith('.json')]
        # Sort by date (filename) descending
        files.sort(reverse=True)
        for filename in files:
            path = os.path.join(LOG_DIR, filename)
            all_sessions.extend(_read_file(path))
    return all_sessions

def _read_file(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def _write_file(path, records):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(records, f, indent=2)
    except IOError as e:
        print(f"Failed to write log file: {e}")
