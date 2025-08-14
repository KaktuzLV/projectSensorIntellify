import os
import psycopg2
from psycopg2.extras import Json, DictCursor
from datetime import datetime, timezone
import validator

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "sensors")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")

TABLE_MAP = {
    "am103": "am103_readings",
    "uc300": "uc300_readings",
    "vicki": "vicki_readings",
    "zenner": "zenner_hourly",
}


class DBWriter:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, port=DB_PORT
        )
        self.conn.autocommit = True

    def safe_parse_time(self, ts_raw):
        dt = self._parse_ts(ts_raw)
        if not dt:
            dt = datetime.now(timezone.utc)
        return dt

    def _parse_ts(self, ts_raw):
        if not ts_raw:
            return datetime.now(timezone.utc)
        try:
            return datetime.fromisoformat(ts_raw.replace('Z', '+00:00'))
        except Exception:
            try:
                if isinstance(ts_raw, str) and ts_raw.startswith("DT#"):
                    ts_str = ts_raw[3:]
                    return datetime.strptime(ts_str, "%Y-%m-%d-%H:%M:%S").replace(tzinfo=timezone.utc)
                if isinstance(ts_raw, (int, float)):
                    if ts_raw > 1e12:
                        return datetime.fromtimestamp(ts_raw / 1000.0, tz=timezone.utc)
                    else:
                        return datetime.fromtimestamp(ts_raw, tz=timezone.utc)
            except Exception:
                pass
        return datetime.now(timezone.utc)

    def write_raw_message(self, topic, client_id, payload, device_type=None, dev_eui=None, reading_time=None):
        with self.conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("""
                INSERT INTO raw_messages (mqtt_topic, mqtt_clientid, payload, device_type, dev_eui, reading_time)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (topic, client_id, Json(payload), device_type, dev_eui, reading_time))
            return cur.fetchone()[0]

    def write_structured_data(self, device_type, dev_eui, structured_data, raw_payload):
        table = TABLE_MAP.get(device_type)
        if not table:
            raise ValueError(f"Unknown device type: {device_type}")

        with self.conn.cursor() as cur:
            if device_type == "am103":
                cur.execute(f"""
                    INSERT INTO {table} (
                        dev_eui, reading_time, battery, co2, humidity, temperature, raw
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (dev_eui, reading_time) DO NOTHING
                """, (
                    dev_eui,
                    structured_data.get("reading_time"),
                    structured_data.get("battery"),
                    structured_data.get("co2"),
                    structured_data.get("humidity"),
                    structured_data.get("temperature"),
                    Json(raw_payload)
                ))

            elif device_type == "uc300":
                cur.execute(f"""
                    INSERT INTO {table} (
                        dev_eui, reading_time, cold_side, hot_side, current_flow, current_power,
                        energy, temp_diff, pt100_1, pt100_2, gpios, extra, raw
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (dev_eui, reading_time) DO NOTHING
                """, (
                    dev_eui,
                    structured_data.get("reading_time"),
                    structured_data.get("cold_side"),
                    structured_data.get("hot_side"),
                    structured_data.get("current_flow"),
                    structured_data.get("current_power"),
                    structured_data.get("energy"),
                    structured_data.get("temp_diff"),
                    structured_data.get("pt100_1"),
                    structured_data.get("pt100_2"),
                    Json(structured_data.get("gpios")),
                    Json(structured_data.get("extra")),
                    Json(raw_payload)
                ))

            elif device_type == "vicki":
                cur.execute(f"""
                    INSERT INTO {table} (
                        dev_eui, device_name, reading_time,
                        battery_voltage, perceive_as_online, child_lock,
                        motor_position, open_percentage, relative_humidity,
                        sensor_temperature, target_temperature, raw
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (dev_eui, reading_time) DO NOTHING
                """, (
                    dev_eui,
                    structured_data.get("device_name"),
                    structured_data.get("reading_time"),
                    structured_data.get("battery_voltage"),
                    structured_data.get("perceive_as_online"),
                    bool(structured_data.get("child_lock")),
                    structured_data.get("motor_position"),
                    structured_data.get("open_percentage"),
                    structured_data.get("relative_humidity"),
                    structured_data.get("sensor_temperature"),
                    structured_data.get("target_temperature"),
                    Json(raw_payload)
                ))

            elif device_type == "zenner":
                cur.execute("""
                    INSERT INTO zenner_devices (dev_eui, device_name)
                    VALUES (%s, %s)
                    ON CONFLICT (dev_eui) DO NOTHING
                """, (
                    dev_eui,
                    structured_data.get("device") 
                ))
            
                for vol in structured_data.get("volumes", []):
                    cur.execute(f"""
                        INSERT INTO {table} (
                            dev_eui, reading_date, hour, volume, source_ts, raw
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (dev_eui, reading_date, hour) DO NOTHING
                    """, (
                        dev_eui,
                        vol["reading_date"],
                        vol["hour"],
                        vol["value"],
                        structured_data.get("reading_time"),
                        Json(raw_payload)
                    ))

            else:
                cur.execute(f"""
                    INSERT INTO {table} (dev_eui, reading_time, raw)
                    VALUES (%s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    dev_eui,
                    structured_data.get("reading_time"),
                    Json(raw_payload)
                ))


    def log_audit(self, raw_id, target_table, target_id=None, status="success", error=None):
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO ingestion_audit (raw_id, target_table, target_id, status, error)
                VALUES (%s, %s, %s, %s, %s)
            """, (raw_id, target_table, target_id, status, error))

    def write_message(self, payload, device_type, mqtt_topic, mqtt_clientid):
        print(f"Processing message for device_type {device_type} from topic {mqtt_topic}")
        validator_function = getattr(validator, device_type, None)

        valid, structured, error = validator_function(payload)
        dev_eui = structured.get("dev_eui") if structured else payload.get("dev_eui") or payload.get("devEUI")
        reading_time = structured.get("reading_time") if structured else payload.get("reading_time")
        reading_time = self.safe_parse_time(reading_time)

        raw_id = self.write_raw_message(mqtt_topic, mqtt_clientid, payload, device_type, dev_eui, reading_time)

        if not valid:
            print(f"Invalid payload for {device_type}: {error}")
            self.log_audit(raw_id, device_type, None, "invalid", error)
            return

        try:
            self.write_structured_data(device_type, dev_eui, structured, payload)
            self.log_audit(raw_id, TABLE_MAP[device_type], None, "success", None)
            print(f"Processed message for {device_type} {dev_eui}")
        except Exception as e:
            self.log_audit(raw_id, TABLE_MAP[device_type], None, "failed", str(e))
            print(f"Error writing structured data: {e}")

    def close(self):
        self.conn.close()
