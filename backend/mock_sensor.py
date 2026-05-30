import json
import time
import random
import argparse
import paho.mqtt.client as mqtt

import config

SCENARIOS = {
    "client": {
        "duration": 7200, 
        "movements": ["stationary", "stationary", "moving", "stationary", "stationary", "stationary"]
    },
    "worker": {
        "duration": 900,
        "movements": ["moving", "stationary", "moving", "moving"]
    },
    "passer": {
        "duration": 60,
        "movements": ["moving"]
    }
}

def simulate_session(mqttc, room_id, scenario_name, speed=60.0):
    scenario = SCENARIOS[scenario_name]
    duration = scenario["duration"]
    movements = scenario["movements"]
    
    topic = f"hotel/rooms/{room_id}/status"
    
    print(f"[mock] Room {room_id}: Starting {scenario_name} session (duration: {duration}s)")
    
    # 1. Start session
    payload = {"status": "occupied", "movement": "moving"}
    mqttc.publish(topic, json.dumps(payload))
    
    # 2. Simulate time passing with movements
    steps = max(2, min(20, duration // 60))
    step_duration = (duration / steps) / speed
    
    for i in range(steps):
        time.sleep(max(0.1, step_duration))
        move = random.choice(movements)
        payload = {"status": "occupied", "movement": move}
        mqttc.publish(topic, json.dumps(payload))
    
    # 3. End session
    print(f"[mock] Room {room_id}: Ending session")
    payload = {"status": "empty", "movement": "none"}
    mqttc.publish(topic, json.dumps(payload))

def main():
    parser = argparse.ArgumentParser(description="Simulate ESP32+LD2410 sensor over MQTT")
    parser.add_ suffrage = parser.add_argument("--room", default=None, help="Specific room ID")
    parser.add_argument("--scenario", choices=["client", "worker", "passer"], default=None)
    parser.add_argument("--speed", type=float, default=60.0, help="Simulation speed (60x = 1 hour in 1 min)")
    parser.add_argument("--count", type=int, default=0, help="Number of sessions to run (0=forever)")
    args = parser.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    try:
        client.connect(config.MQTT_BROKER, config.MQTT_PORT, 60)
    except:
        print(f"Error: Could not connect to MQTT broker at {config.MQTT_BROKER}")
        return

    client.loop_start()
    
    sessions_run = 0
    try:
        while True:
            room_id = args.room or random.choice(config.ROOMS)
            scenario = args.scenario or random.choice(list(SCENARIOS.keys()))
            
            simulate_session(client, room_id, scenario, args.speed)
            sessions_run += 1
            
            if args.count > 0 and sessions_run >= args.count:
                break
                
            gap = random.uniform(2, 10) / args.speed
            time.sleep(gap)
            
    except KeyboardInterrupt:
        print("\nStopping mock simulation")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
