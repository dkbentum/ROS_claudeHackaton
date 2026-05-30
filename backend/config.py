import os

def load_env():
    """
    Manual .env loader for systems without python-dotenv.
    Reads backend/.env and sets environment variables.
    """
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, val = line.split('=', 1)
                    # Real environment variables take priority
                    os.environ.setdefault(key.strip(), val.strip())

# Load environment before defining constants
load_env()

MQTT_BROKER = os.environ.get("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.environ.get("MQTT_PORT", 1883))
MQTT_TOPIC = "hotel/rooms/+/status"

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

HTTP_HOST = "0.0.0.0"
HTTP_PORT = 8000

ROOMS = [
    "101", "102", "103", "104", "105",
    "106", "107", "108", "109", "110",
    "201", "202", "203", "204", "205"
]
