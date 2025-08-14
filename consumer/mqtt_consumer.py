import os
import json
import paho.mqtt.client as mqtt
from db_writer import DBWriter

ORG_CONFIG = os.getenv("ORGS", "")
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_TOPIC_BASE = os.getenv("MQTT_TOPIC_BASE", "sensors")

DEVICE_MAP = {
    "AM103": "am103",
    "UC300": "uc300",
    "VICKI": "vicki",
    "ZENNER": "zenner",
}

db_writer = DBWriter()

orgs = {}
for org_entry in ORG_CONFIG.split(","):
    if org_entry:
        parts = org_entry.split(":")
        if len(parts) == 3:
            org_name, user, password = parts
            orgs[org_name] = (user, password)

def detect_device_type(topic):
    parts = topic.split('/')
    if len(parts) >= 3:
        dev_type = parts[2].upper()
        return DEVICE_MAP.get(dev_type)
    return None

def get_org_from_topic(topic):
    parts = topic.split('/')
    if len(parts) >= 2:
        return parts[1]
    return None

def on_connect(client, userdata, flags, rc):
    print(f"[{userdata['org']}] Connected with result code {rc}")
    topic = f"{MQTT_TOPIC_BASE}/{userdata['org']}/#"
    client.subscribe(topic)
    print(f"[{userdata['org']}] Subscribed to {topic}")

def on_message(client, userdata, msg):
    print(f"[{userdata['org']}] Received message on {msg.topic}")
    try:
        payload = json.loads(msg.payload.decode())
    except json.JSONDecodeError:
        print(f"[{userdata['org']}] Invalid JSON received:", msg.payload)
        return

    device_type = detect_device_type(msg.topic)
    if not device_type:
        print(f"[{userdata['org']}] Unknown device type for topic {msg.topic}")
        return
        
    db_writer.write_message(
        payload=payload,
        device_type=device_type,
        mqtt_topic=msg.topic,
        mqtt_clientid=client._client_id.decode()
    )
    print(f"[{userdata['org']}] Stored message for device_type {device_type}")

def start_consumer(org_name, user, password):
    print(f"Starting consumer for org: {org_name}")
    client = mqtt.Client(userdata={"org": org_name})
    client.username_pw_set(user, password)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    return client

if __name__ == "__main__":
    clients = []
    for org_name, (user, password) in orgs.items():
        clients.append(start_consumer(org_name, user, password))

    try:
        while True:
            pass
    except KeyboardInterrupt:
        for client in clients:
            client.loop_stop()
            client.disconnect()
