import time
import os
import sys

import config
import mqtt_handler
import server

def main():
    print("\n" + "="*50)
    print(" ROS -- Room Occupancy System Backend ")
    print("="*50)

    print(f"MQTT Broker:   {config.MQTT_BROKER}:{config.MQTT_PORT}")
    print(f"HTTP API:      http://localhost:{config.HTTP_PORT}")
    print(f"Rooms Tracked: {len(config.ROOMS)}")
    
    if config.ANTHROPIC_API_KEY:
        print("Claude AI:     Enabled (claude-haiku-4-5-20251001)")
    else:
        print("Claude AI:     Disabled (Using local fallback classification)")
        print("               Set ANTHROPIC_API_KEY in backend/.env to enable AI.")

    print("\nStarting MQTT listener...")
    try:
        mqtt_client = mqtt_handler.start()
    except Exception as e:
        print(f"\n[!!] Could not connect to MQTT broker at {config.MQTT_BROKER}")
        print("     Ensure Mosquitto is installed and running.")
        print("     Windows: winget install EclipseFoundation.Mosquitto")
        sys.exit(1)

    print("Starting HTTP server...")
    httpd = server.start()

    print("\n" + "="*50)
    print(" READY. System is monitoring room presence. ")
    print(" Dashboard polls: http://localhost:8000 ")
    print(" To simulate a sensor: python mock_sensor.py ")
    print("="*50 + "\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping system...")
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        print("Goodbye.")

if __name__ == "__main__":
    main()
