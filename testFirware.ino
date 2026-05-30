/*************************************************************
  ESP32 MQTT DUMMY SESSION TESTER
  ============================================================
  PURPOSE:
  - Test MQTT pipeline BEFORE using LD2410 sensor
  - Sends fake session data every 5 seconds

  FLOW:
  ESP32 → MQTT Broker → Python Receiver

  MESSAGE FORMAT:
  room=ROOM_1,total=180,motion=40,stationary=140

*************************************************************/


#include <WiFi.h>
#include <PubSubClient.h>


/* ================= WIFI CONFIG ================= */
const char* WIFI_SSID = "biig_bug";
const char* WIFI_PASS = "FIND_12_cnt";


/* ================= MQTT CONFIG ================= */
const char* MQTT_SERVER = "192.168.1.123"; // your PC IP
const int MQTT_PORT = 1883;
const char* TOPIC = "ROS";


/* ================= ROOM ID ================= */
String ROOM_ID = "ROOM_1";


/* ================= MQTT CLIENT ================= */
WiFiClient espClient;
PubSubClient client(espClient);


/* ================= TIMER ================= */
unsigned long lastSendTime = 0;
const unsigned long SEND_INTERVAL = 5000; // 5 seconds


/* ============================================================
   CONNECT WIFI
============================================================ */
void connectWiFi() {

  WiFi.begin(WIFI_SSID, WIFI_PASS);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
}


/* ============================================================
   CONNECT MQTT
============================================================ */
void reconnectMQTT() {

  while (!client.connected()) {
    client.connect("ESP32_DUMMY");
    delay(500);
  }
}


/* ============================================================
   GENERATE FAKE SESSION DATA
============================================================ */
String generateFakeSession() {

  /*
    We simulate random session data so you can test:
    - Python parsing
    - MQTT pipeline
    - Dashboard logic later
  */

  int total = random(60, 300);        // 1–5 minutes
  int motion = random(10, total/2);   // motion part
  int stationary = total - motion;    // rest stationary

  String message =
    "room=" + ROOM_ID +
    ",total=" + String(total) +
    ",motion=" + String(motion) +
    ",stationary=" + String(stationary);

  return message;
}


/* ============================================================
   SETUP
============================================================ */
void setup() {

  Serial.begin(115200);

  connectWiFi();

  client.setServer(MQTT_SERVER, MQTT_PORT);

  reconnectMQTT();

  randomSeed(analogRead(0)); // better randomness
}


/* ============================================================
   LOOP
============================================================ */
void loop() {

  if (!client.connected()) {
    reconnectMQTT();
  }

  client.loop();


  unsigned long now = millis();


  /* ================= SEND EVERY 5 SECONDS ================= */
  if (now - lastSendTime > SEND_INTERVAL) {

    lastSendTime = now;

    String msg = generateFakeSession();

    client.publish(TOPIC, msg.c_str());

    Serial.println("Sent: " + msg);
  }
}