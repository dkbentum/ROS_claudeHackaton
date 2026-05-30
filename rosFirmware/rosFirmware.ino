/*************************************************************
  ESP32 + LD2410 MQTT SESSION TRACKER
  ============================================================
  WHAT THIS DOES:
  - Detects human presence using LD2410
  - Tracks motion vs stationary time
  - Ends session after absence timeout
  - Sends MQTT message to PC broker

  OUTPUT FORMAT:
  room=ROOM_1,total=180,motion=40,stationary=140

*************************************************************/


#include <WiFi.h>
#include <PubSubClient.h>


/* ===================== WIFI CONFIG ===================== */
const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";


/* ===================== MQTT CONFIG ===================== */
const char* MQTT_SERVER = "192.168.1.123";  // PC IP
const int   MQTT_PORT   = 1883;
const char* TOPIC       = "ROS";


/* ===================== ROOM ID ===================== */
String ROOM_ID = "ROOM_1";


/* ===================== TIME SETTINGS ===================== */
const unsigned long ABSENCE_TIMEOUT = 10000; // 10 seconds


/* ===================== MQTT CLIENT ===================== */
WiFiClient espClient;
PubSubClient client(espClient);


/* ===================== SESSION VARIABLES ===================== */
bool sessionActive = false;

unsigned long sessionStart = 0;
unsigned long lastPresenceTime = 0;

unsigned long motionStart = 0;
unsigned long stationaryStart = 0;

unsigned long motionTime = 0;
unsigned long stationaryTime = 0;


/* ===================== SENSOR STATE ===================== */
enum State {
  NO_TARGET,
  MOVING,
  STATIONARY
};

State lastState = NO_TARGET;


/* ============================================================
   WIFI CONNECT
============================================================ */
void connectWiFi() {

  WiFi.begin(WIFI_SSID, WIFI_PASS);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
}


/* ============================================================
   MQTT RECONNECT
============================================================ */
void reconnectMQTT() {

  while (!client.connected()) {
    client.connect("ESP32_LD2410");
    delay(500);
  }
}


/* ============================================================
   FAKE SENSOR READER (PLACEHOLDER)
   ------------------------------------------------------------
   Replace this with LD2410 UART parsing later.
============================================================ */
State readSensor() {

  /*
    TODO:
    Replace this function with real LD2410 data parsing.

    For now:
    - randomly simulate behavior OR test manually
  */

  return NO_TARGET; // placeholder
}


/* ============================================================
   SESSION START
============================================================ */
void startSession() {

  sessionActive = true;

  sessionStart = millis();
  lastPresenceTime = millis();

  motionTime = 0;
  stationaryTime = 0;

  motionStart = 0;
  stationaryStart = 0;
}


/* ============================================================
   SESSION END + PUBLISH
============================================================ */
void endSession() {

  unsigned long total = millis() - sessionStart;

  String message =
    "room=" + ROOM_ID +
    ",total=" + String(total / 1000) +
    ",motion=" + String(motionTime / 1000) +
    ",stationary=" + String(stationaryTime / 1000);

  client.publish(TOPIC, message.c_str());

  sessionActive = false;
}


/* ============================================================
   UPDATE TIMERS BASED ON STATE
============================================================ */
void updateTiming(State state) {

  unsigned long now = millis();

  if (state == MOVING) {

    if (motionStart == 0) {
      motionStart = now;
    }

    if (stationaryStart != 0) {
      stationaryTime += now - stationaryStart;
      stationaryStart = 0;
    }

    motionStart = now;
  }


  else if (state == STATIONARY) {

    if (stationaryStart == 0) {
      stationaryStart = now;
    }

    if (motionStart != 0) {
      motionTime += now - motionStart;
      motionStart = 0;
    }

    stationaryStart = now;
  }


  lastPresenceTime = now;
}


/* ============================================================
   SETUP
============================================================ */
void setup() {

  Serial.begin(115200);

  connectWiFi();

  client.setServer(MQTT_SERVER, MQTT_PORT);

  reconnectMQTT();
}


/* ============================================================
   MAIN LOOP
============================================================ */
void loop() {

  if (!client.connected()) {
    reconnectMQTT();
  }

  client.loop();


  State currentState = readSensor(); // replace later with LD2410

  unsigned long now = millis();


  /* ================= SESSION START ================= */
  if (!sessionActive && currentState != NO_TARGET) {
    startSession();
  }


  /* ================= SESSION ACTIVE ================= */
  if (sessionActive) {

    updateTiming(currentState);


    /* ================= ABSENCE DETECTION ================= */
    if (currentState == NO_TARGET) {

      if (now - lastPresenceTime > ABSENCE_TIMEOUT) {

        endSession();
      }
    }
  }


  lastState = currentState;

  delay(200); // small stability delay
}