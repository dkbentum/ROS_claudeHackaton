import json
import threading
import time
from datetime import datetime
import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

import config
import claude_engine
import logger

# Shared state
room_state = {rid: {"id": rid, "occupied": False, "category": None, "since": None} for rid in config.ROOMS}
completed_sessions = []
_lock = threading.Lock()

# Internal tracking
_active = {}      # { room_id: {start: float, movements: list} }
_id_counter = [0] # Monotonic counter

def _on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to MQTT broker at {config.MQTT_BROKER}:{config.MQTT_PORT} (code: {reason_code})")
    client.subscribe(config.MQTT_TOPIC)

def _on_message(client, userdata, msg):
    try:
        # Topic format: hotel/rooms/<room_id>/status
        parts = msg.topic.split('/')
        if len(parts) < 3: return
        
        room_id = parts[2]
        if room_id not in config.ROOMS: return

        payload = json.loads(msg.payload.decode())
        status = payload.get("status")       # "occupied" | "empty"
        movement = payload.get("movement")   # "moving" | "stationary" | "none"

        with _lock:
            if status == "occupied":
                if room_id not in _active:
                    start_time = time.time()
                    now_str = datetime.now().strftime("%H:%M")
                    _active[room_id] = {"start": start_time, "movements": []}
                    
                    room_state[room_id].update({
                        "occupied": True,
                        "since": now_str,
                        "category": "In Progress..."
                    })
                
                if movement and movement != "none":
                    _active[room_id]["movements"].append(movement)
                
                room_state[room_id]["occupied"] = True

            elif status == "empty":
                if room_id in _active:
                    session_data = _active.pop(room_id)
                    duration = int(time.time() - session_data["start"])
                    movements = session_data["movements"]
                    
                    # Reset live state
                    room_state[room_id].update({
                        "occupied": False,
                        "category": None,
                        "since": None
                    })
                    
                    # Finalize session in background thread to avoid blocking MQTT loop
                    threading.Thread(
                        target=_finalize_session, 
                        args=(room_id, duration, movements), 
                        daemon=True
                    ).start()

    except Exception as e:
        print(f"Error in MQTT message callback: {e}")

def _finalize_session(room_id, duration_seconds, movements):
    category = claude_engine.classify_session(room_id, duration_seconds, movements)
    
    # Format duration
    if duration_seconds < 3600:
        minutes = duration_seconds // 60
        seconds = duration_seconds % 60
        duration_str = f"{minutes}m {seconds}s"
    else:
        hours = duration_seconds // 3600
        minutes = (duration_seconds % 3600) // 60
        duration_str = f"{hours}h {minutes}m"

    _id_counter[0] += 1
    record = {
        "id": _id_counter[0],
        "room": room_id,
        "category": category,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M"),
        "duration": duration_str,
        "duration_seconds": duration_seconds
    }

    with _lock:
        completed_sessions.append(record)
    
    logger.log_session(record)
    print(f"[session] room {room_id} -> {category} ({duration_str})")

def start():
    client = mqtt.Client(CallbackAPIVersion.VERSION2)
    client.on_connect = _on_connect
    client.on_message = _on_message

    client.connect(config.MQTT_BROKER, config.MQTT_PORT, 60)
    client.loop_start()
    return client
