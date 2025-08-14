def validate(data):
    try:
        required_fields = [
            "devEUI", "time", "batteryVoltage", "perceiveAsOnline",
            "childLock", "motorPosition", "openPercentage",
            "relativeHumidity", "sensorTemperature", "targetTemperature",
            "deviceName",
        ]

        for field in required_fields:
            if field not in data:
                return False, None, f"Missing field: {field}"

        if not (0 <= data["relativeHumidity"] <= 100):
            return False, None, "Invalid humidity"
        if not (-50 <= data["sensorTemperature"] <= 80):
            return False, None, "Invalid sensor temperature"
        if not (0 <= data["targetTemperature"] <= 50):
            return False, None, "Invalid target temperature"

        structured = {
            "dev_eui": data["devEUI"],
            "device_name": data["deviceName"],
            "reading_time": data["time"],
            "battery_voltage": data["batteryVoltage"],
            "perceive_as_online": data["perceiveAsOnline"],
            "child_lock": data["childLock"],
            "motor_position": data["motorPosition"],
            "open_percentage": data["openPercentage"],
            "relative_humidity": data["relativeHumidity"],
            "sensor_temperature": data["sensorTemperature"],
            "target_temperature": data["targetTemperature"],
            "raw": data
        }

        return True, structured, None
    except Exception as e:
        return False, None, str(e)
