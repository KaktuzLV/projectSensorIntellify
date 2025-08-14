def validate(data):
    try:
        required_fields = ["devEUI", "battery", "co2", "humidity", "temperature", "time"]
        for field in required_fields:
            if field not in data:
                return False, None, f"Missing field: {field}"

        battery = data["battery"]
        co2 = data["co2"]
        humidity = data["humidity"]
        temperature = data["temperature"]


        if not (0 <= battery <= 100):
            return False, None, "Invalid battery level"
        if not (0 <= co2 <= 5000):
            return False, None, "Invalid CO2 level"
        if not (0 <= humidity <= 100):
            return False, None, "Invalid humidity"
        if not (-50 <= temperature <= 80):
            return False, None, "Invalid temperature"

        structured = {
            "dev_eui": data["devEUI"],
            "battery": battery,
            "co2": co2,
            "humidity": humidity,
            "temperature": temperature,
            "reading_time": data["time"],
            "raw": data
        }
        return True, structured, None

    except Exception as e:
        return False, None, str(e)
