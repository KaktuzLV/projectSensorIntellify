from datetime import datetime

def validate(data):
    try:
        required_fields = ["devEUI", "device", "ok", "time", "volumes"]
        for field in required_fields:
            if field not in data:
                return False, None, f"Missing field: {field}"

        if data["ok"] is not True:
            return False, None, "Device status not OK"

        if not isinstance(data["volumes"], list) or len(data["volumes"]) == 0:
            return False, None, "Volumes list is empty or invalid"

        reading_ts = datetime.fromisoformat(data["time"].replace("Z", "+00:00"))
        reading_date = reading_ts.date() 
        structured_volumes = []
        for entry in data["volumes"]:
            if "hour" not in entry or "val" not in entry:
                return False, None, "Volume entry missing fields"
            if not (0 <= entry["hour"] <= 23):
                return False, None, f"Invalid hour value: {entry['hour']}"
            if entry["val"] < 0:
                return False, None, f"Invalid volume value: {entry['val']}"
            structured_volumes.append({
                "hour": entry["hour"],
                "value": entry["val"],
                "reading_date": reading_date
            })

        structured = {
            "dev_eui": data["devEUI"],
            "device": data["device"],
            "reading_time": reading_ts,
            "volumes": structured_volumes,
            "raw": data
        }
        return True, structured, None

    except Exception as e:
        return False, None, str(e)
