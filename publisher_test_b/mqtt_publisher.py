import os
import json
import time
import paho.mqtt.publish as publish

mqtt_host = os.getenv("MQTT_HOST", "localhost")
mqtt_port = int(os.getenv("MQTT_PORT", 1883))
mqtt_user = os.getenv("MQTT_USER", "user")
mqtt_pass = os.getenv("MQTT_PASSWORD", "password")
mqtt_topic_base = os.getenv("MQTT_TOPIC_BASE", "sensors")
mqtt_org = os.getenv("MQTT_ORG", "orgB") 

test_payloads = [
    {
        "battery": 44,
        "co2": 512,
        "devEUI": "24e124725d021011",
        "humidity": 48,
        "temperature": 22.1,
        "time": "2024-06-30T12:32:42.315022Z"
    },
    {
        "OstasSkati_cold_side": 2480,
        "OstasSkati_current_flow": 0,
        "OstasSkati_current_power": 0,
        "OstasSkati_energy": 1429938,
        "OstasSkati_hot_side": 2460,
        "OstasSkati_temp_diff": -20,
        "devEUI": "24e124445d226973",
        "pt100_1": 12.2,
        "pt100_2": 12.1,
        "time": "2024-06-30T12:33:10.709277Z"
    }
]

device_topics = [
    ("AM103", test_payloads[0]),
    ("UC300", test_payloads[1])
]

time.sleep(5) 

while True:
    for device_type, payload in device_topics:
        topic = f"{mqtt_topic_base}/{mqtt_org}/{device_type}/{payload['devEUI']}"
        publish.single(
            topic,
            json.dumps(payload),
            hostname=mqtt_host,
            port=mqtt_port,
            auth={"username": mqtt_user, "password": mqtt_pass}
        )
        print(f"Sent to {topic}: {payload}")
        time.sleep(1)
    time.sleep(5)
