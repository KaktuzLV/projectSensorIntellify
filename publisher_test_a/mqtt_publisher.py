import os
import json
import time
import paho.mqtt.publish as publish
import hashlib, json

mqtt_host = os.getenv("MQTT_HOST", "localhost")
mqtt_port = int(os.getenv("MQTT_PORT", 1883))
mqtt_user = os.getenv("MQTT_USER", "user")
mqtt_pass = os.getenv("MQTT_PASSWORD", "password")
mqtt_topic_base = os.getenv("MQTT_TOPIC_BASE", "sensors") 
mqtt_org = os.getenv("MQTT_ORG", "orgA")  

test_payloads = [
    #AM103
    {
        "battery": 44,
        "co2": 512,
        "devEUI": "24e124725d021011",
        "humidity": 48,
        "temperature": 22.1,
        "time": "2025-06-30T12:32:42.315022Z"
    },
    #UC300
    {
        "OstasSkati_cold_side": 2480,
        "OstasSkati_current_flow": 0,
        "OstasSkati_current_power": 0,
        "OstasSkati_energy": 1429938,
        "OstasSkati_hot_side": 2460,
        "OstasSkati_temp_diff": -20,
        "adv_1": 0,
        "devEUI": "24e124445d226973",
        "gpio_in_1": "off",
        "gpio_in_2": "off",
        "gpio_in_3": "off",
        "gpio_in_4": "off",
        "gpio_out_1": "off",
        "gpio_out_2": "off",
        "pt100_1": 12.2,
        "pt100_2": 12.1,
        "time": "2025-06-30T12:33:10.709277Z"
    },
    #Vicki
    {
        "applicationID": 5,
        "attachedBackplate": True,
        "batteryVoltage": 3.3,
        "brokenSensor": False,
        "calibrationFailed": False,
        "childLock": 1,
        "devEUI": "70b3d52dd301015d",
        "deviceName": "Vicki-VWMT",
        "highMotorConsumption": False,
        "lowMotorConsumption": False,
        "motorPosition": 6,
        "motorRange": 515,
        "newVersion": True,
        "openPercentage": 98.83495145631068,
        "openWindow": False,
        "perceiveAsOnline": True,
        "relativeHumidity": 50,
        "sensorTemperature": 23.588263633251334,
        "targetTemperature": 24,
        "time": "2025-06-30T12:33:01.634324Z"
    },
    #Zenner
    {
        "devEUI": "04b6480450052428",
        "device": "ZennerSP12",
        "ok": True,
        "time": "2025-06-30T09:19:46.242854Z",
        "volumes": [
            {"hour": 10, "val": 1024346},
            {"hour": 11, "val": 1024492},
            {"hour": 12, "val": 1024673}
        ]
    },
]

device_topics = [
    ("AM103", test_payloads[0]),
    ("UC300", test_payloads[1]),
    ("VICKI", test_payloads[2]),
    ("ZENNER", test_payloads[3]),
    #("EL_METER", test_payloads[4]),
    # ("SCHNEIDER", test_payloads[5]),
    # ("WAGO", test_payloads[6]),
    # ("CORRIGO", test_payloads[7])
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