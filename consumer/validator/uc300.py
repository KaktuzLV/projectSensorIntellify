from datetime import datetime

def validate(data):
    try:
        data = {k.replace("OstasSkati_", ""): v for k, v in data.items()}

        required_fields = ["devEUI", "time", "cold_side", "hot_side", "current_flow", "current_power", "energy"]
        for field in required_fields:
            if field not in data:
                return False, None, f"Missing field: {field}"

        cold_side = data["cold_side"]
        hot_side = data["hot_side"]
        current_flow = data["current_flow"]
        current_power = data["current_power"]
        energy = data["energy"]

        if cold_side < 0 or hot_side < 0:
            return False, None, "Invalid temperature values"

        structured = {
            "dev_eui": data["devEUI"],
            "cold_side": cold_side,
            "hot_side": hot_side,
            "current_flow": current_flow,
            "current_power": current_power,
            "energy": energy,
            "reading_time": data["time"],
            "raw": data
        }
        return True, structured, None

    except Exception as e:
        return False, None, str(e)
