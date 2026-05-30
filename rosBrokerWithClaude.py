"""
============================================================
MQTT + HYBRID AI SESSION ENGINE (CLAUDE INTEGRATED)
============================================================

WHAT THIS SYSTEM DOES
---------------------

1. Receives sensor data via MQTT (ESP32 + LD2410)
2. Parses session data:
      room, total, motion, stationary

3. Runs LOCAL CLASSIFICATION FIRST:
      - Fast rules (no API cost)
      - Gives initial label: Client / Worker / Passer

4. Collects sessions into batches of 10

5. Sends batch to CLAUDE AI:
      - Claude validates or corrects labels
      - Returns final classification

6. Logs everything:
      timestamp | room | stats | local | AI final

============================================================
"""

# ============================================================
# IMPORTS
# ============================================================

import paho.mqtt.client as mqtt   # MQTT communication
import os                         # file/folder handling
from datetime import datetime     # timestamps

import anthropic                  # Claude API SDK


# ============================================================
# CONFIGURATION
# ============================================================

BROKER_IP = "localhost"          # MQTT broker (your PC)
BROKER_PORT = 1883               # default Mosquitto port
TOPIC = "ROS"                    # ESP32 publishes here

BATCH_SIZE = 10                  # number of sessions per AI call
LOG_DIR = "logs"                 # folder where logs are stored


# ============================================================
# LOCAL CLASSIFICATION THRESHOLDS (EDITABLE)
# ============================================================

PASSER_MAX_DURATION = 30          # seconds → very short visits
WORKER_MOTION_RATIO = 0.65        # high movement → worker
CLIENT_STATIONARY_RATIO = 0.55    # mostly stationary → client


# ============================================================
# INITIALIZE CLAUDE CLIENT
# ============================================================

# This reads your API key from environment variables
client_ai = anthropic.Anthropic()


# ============================================================
# MEMORY STORAGE (BATCH BUFFER)
# ============================================================

batch_buffer = []


# ============================================================
# CREATE LOG DIRECTORY IF NOT EXISTS
# ============================================================

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)


# ============================================================
# GET LOG FILE (DAILY FILE SYSTEM)
# ============================================================

def get_log_file():
    """
    Creates a new file per day:
    logs/2026-05-30.txt
    """
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(LOG_DIR, f"{today}.txt")


# ============================================================
# PARSE MQTT MESSAGE
# ============================================================

def parse_session(message: str):
    """
    Converts:
        room=ROOM_1,total=120,motion=40,stationary=80

    Into:
        {"room": "...", "total": 120, ...}
    """

    data = {}

    # split message into key=value chunks
    for part in message.split(","):

        if "=" not in part:
            continue

        key, value = part.split("=", 1)

        # convert numbers automatically
        if value.isdigit():
            value = int(value)

        data[key] = value

    return data


# ============================================================
# LOCAL EDGE CLASSIFIER (FAST RULES)
# ============================================================

def local_classify(session):
    """
    Fast decision without AI.
    Used to pre-label data before Claude validation.
    """

    total = session.get("total", 0)
    motion = session.get("motion", 0)
    stationary = session.get("stationary", 0)

    # RULE 1: extremely short visit → Passer
    if total < PASSER_MAX_DURATION:
        return "Passer"

    # calculate ratios safely
    motion_ratio = motion / total if total > 0 else 0
    stationary_ratio = stationary / total if total > 0 else 0

    # RULE 2: heavy movement → Worker
    if motion_ratio > WORKER_MOTION_RATIO:
        return "Worker"

    # RULE 3: mostly stationary → Client
    if stationary_ratio > CLIENT_STATIONARY_RATIO:
        return "Client"

    # fallback (safe default)
    return "Client"


# ============================================================
# CLAUDE AI VALIDATION FUNCTION
# ============================================================

def ai_validate(batch):
    """
    Sends batch to Claude and returns corrected labels.

    INPUT:
        batch = [
            {session, local},
            ...
        ]

    OUTPUT:
        ["Client", "Worker", "Passer", ...]
    """

    # Build prompt for Claude
    prompt = "You are a classification system.\n\n"
    prompt += "Each session must be labeled as ONLY one of:\n"
    prompt += "Client, Worker, Passer\n\n"
    prompt += "Return ONLY one label per line in same order.\n\n"

    for i, item in enumerate(batch):

        s = item["session"]
        local = item["local"]

        prompt += (
            f"Session {i+1}: "
            f"room={s.get('room')} "
            f"total={s.get('total')} "
            f"motion={s.get('motion')} "
            f"stationary={s.get('stationary')} "
            f"LOCAL={local}\n"
        )

    # Call Claude API
    response = client_ai.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=200,
        temperature=0,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # Extract text response
    text = response.content[0].text.strip()

    # Split into lines → final labels
    return [line.strip() for line in text.split("\n")]


# ============================================================
# LOGGING FUNCTION
# ============================================================

def write_log(session, local_label, ai_label):
    """
    Writes final processed session into daily log file.
    """

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    line = (
        f"{timestamp} | "
        f"{session.get('room')} | "
        f"{session.get('total')} | "
        f"{session.get('motion')} | "
        f"{session.get('stationary')} | "
        f"{local_label} | "
        f"{ai_label}\n"
    )

    with open(get_log_file(), "a", encoding="utf-8") as f:
        f.write(line)


# ============================================================
# PROCESS BATCH (SEND TO CLAUDE)
# ============================================================

def process_batch():

    global batch_buffer

    print("\n🧠 ====================================")
    print("🧠 SENDING BATCH TO CLAUDE AI")
    print("🧠 ====================================\n")

    # get AI results
    ai_results = ai_validate(batch_buffer)

    # loop through batch
    for i, item in enumerate(batch_buffer):

        session = item["session"]
        local_label = item["local"]
        ai_label = ai_results[i]

        # print full debug info
        print("--------------------------------------------------")
        print(f"ROOM       : {session.get('room')}")
        print(f"TOTAL      : {session.get('total')}")
        print(f"MOTION     : {session.get('motion')}")
        print(f"STATIONARY : {session.get('stationary')}")
        print(f"LOCAL      : {local_label}")
        print(f"CLAUDE AI  : {ai_label}")
        print("--------------------------------------------------\n")

        # write final log
        write_log(session, local_label, ai_label)

    # reset batch after processing
    batch_buffer = []


# ============================================================
# MQTT CALLBACK
# ============================================================

def on_connect(client, userdata, flags, reason_code, properties=None):

    print("\n✅ CONNECTED TO MQTT BROKER")
    print(f"📡 SUBSCRIBED TO TOPIC: {TOPIC}\n")

    client.subscribe(TOPIC)


def on_message(client, userdata, msg):

    global batch_buffer

    # decode MQTT message
    message = msg.payload.decode("utf-8")

    # parse into structured data
    session = parse_session(message)

    # local classification (fast edge logic)
    local_label = local_classify(session)

    # add to batch
    batch_buffer.append({
        "session": session,
        "local": local_label
    })

    # FULL DEBUG OUTPUT (as requested)
    print("\n================ NEW SESSION =================")
    print(f"RAW MESSAGE   : {message}")
    print(f"PARSED DATA   : {session}")
    print(f"LOCAL LABEL   : {local_label}")
    print(f"BATCH STATUS  : {len(batch_buffer)}/{BATCH_SIZE}")
    print("==============================================\n")

    # if batch is full → send to Claude
    if len(batch_buffer) >= BATCH_SIZE:

        print("\n🔥 BATCH FULL → CALLING CLAUDE AI...\n")
        process_batch()


# ============================================================
# MQTT CLIENT STARTUP
# ============================================================

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_message = on_message

print("🚀 STARTING HYBRID MQTT + CLAUDE AI ENGINE...")

client.connect(BROKER_IP, BROKER_PORT, 60)

client.loop_forever()