import sys
import os
import socket
import importlib.util
from datetime import datetime

# Add current dir to path to import config
sys.path.append(os.path.dirname(__file__))
import config

def check_package(name):
    return importlib.util.find_spec(name) is not None

def main():
    print("\n ROS Pre-flight Setup Check")
    print("="*40)
    
    # 1. Python Version
    print(f"  [OK]  Python version     ->  {sys.version.split()[0]}")
    
    # 2. Dependencies
    pkgs = [("paho.mqtt", "paho-mqtt"), ("anthropic", "anthropic")]
    all_pkgs = True
    for mod, name in pkgs:
        if check_package(mod):
            print(f"  [OK]  {name.ljust(18)} ->  Installed")
        else:
            print(f"  [!!]  {name.ljust(18)} ->  NOT FOUND")
            all_pkgs = False
    
    if not all_pkgs:
        print("\nMissing dependencies. Run: pip install -r requirements.txt")
        sys.exit(1)

    # 3. API Key
    key = config.ANTHROPIC_API_KEY
    if key and key != "sk-ant-...your-key-here...":
        print(f"  [OK]  Anthropic API Key  ->  Set (ends in ...{key[-4:]})")
    else:
        print("  [--]  Anthropic API Key  ->  Empty (Claude disabled)")

    # 4. MQTT Broker
    print(f"  Checking MQTT broker at {config.MQTT_BROKER}:{config.MQTT_PORT}...")
    try:
        s = socket.create_connection((config.MQTT_BROKER, config.MQTT_PORT), timeout=3)
        s.close()
        print(f"  [OK]  MQTT Broker        ->  Reachable")
    except:
        print(f"  [!!]  MQTT Broker        ->  UNREACHABLE")
        print("        Ensure Mosquitto is running.")

    # 5. Claude Live Check (Optional)
    if key:
        print("  Checking Claude API...")
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=key)
            # Minimal call
            client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=5,
                messages=[{"role": "user", "content": "Reply: OK"}]
            )
            print(f"  [OK]  Claude API call    ->  Success")
        except Exception as e:
            print(f"  [!!]  Claude API call    ->  Failed: {e}")

    print("="*40)
    print("If MQTT and dependencies are OK, you can start the system:")
    print("  python backend/main.py")
    print("\nIn another terminal, simulate a sensor:")
    print("  python backend/mock_sensor.py")
    print("="*40 + "\n")

if __name__ == "__main__":
    main()
