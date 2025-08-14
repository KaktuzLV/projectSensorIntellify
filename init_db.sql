CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS raw_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    mqtt_topic TEXT,
    mqtt_clientid TEXT,
    payload JSONB NOT NULL,
    device_type TEXT,
    dev_eui TEXT,
    reading_time TIMESTAMPTZ,
    validation_status TEXT DEFAULT 'pending', 
    validation_error TEXT,
    CONSTRAINT raw_payload_not_null CHECK (payload IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS idx_raw_messages_dev_eui ON raw_messages(dev_eui);
CREATE INDEX IF NOT EXISTS idx_raw_messages_received_at ON raw_messages(received_at);


CREATE TABLE IF NOT EXISTS am103_readings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dev_eui TEXT NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reading_time TIMESTAMPTZ NOT NULL,
    battery SMALLINT CHECK (battery BETWEEN 0 AND 100),
    co2 INTEGER CHECK (co2 >= 0 AND co2 <= 100000),
    humidity NUMERIC(5,2) CHECK (humidity >= 0 AND humidity <= 100),
    temperature NUMERIC(6,3) CHECK (temperature BETWEEN -80 AND 120),
    raw JSONB,
    inserted_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (dev_eui, reading_time)
);
CREATE INDEX IF NOT EXISTS idx_am103_dev_time ON am103_readings(dev_eui, reading_time);
CREATE INDEX IF NOT EXISTS idx_am103_reading_time ON am103_readings(reading_time);

CREATE TABLE IF NOT EXISTS uc300_readings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dev_eui TEXT NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reading_time TIMESTAMPTZ NOT NULL,
    cold_side NUMERIC,
    hot_side NUMERIC,
    current_flow NUMERIC,
    current_power NUMERIC,
    energy NUMERIC,
    temp_diff NUMERIC,
    pt100_1 NUMERIC,
    pt100_2 NUMERIC,
    gpios JSONB, 
    extra JSONB,    
    raw JSONB,
    inserted_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (dev_eui, reading_time)
);
CREATE INDEX IF NOT EXISTS idx_uc300_dev_time ON uc300_readings(dev_eui, reading_time);

CREATE TABLE IF NOT EXISTS vicki_readings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dev_eui TEXT NOT NULL,
    device_name TEXT,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reading_time TIMESTAMPTZ NOT NULL,
    battery_voltage NUMERIC(5,3),
    perceive_as_online BOOLEAN,
    child_lock BOOLEAN,
    motor_position INTEGER,
    open_percentage NUMERIC(7,5),
    relative_humidity NUMERIC(5,2),
    sensor_temperature NUMERIC(6,4),
    target_temperature NUMERIC(6,3),
    raw JSONB,
    inserted_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (dev_eui, reading_time)
);
CREATE INDEX IF NOT EXISTS idx_vicki_dev_time ON vicki_readings(dev_eui, reading_time);

CREATE TABLE IF NOT EXISTS zenner_devices (
    dev_eui TEXT PRIMARY KEY,
    device_name TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS zenner_hourly (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dev_eui TEXT NOT NULL REFERENCES zenner_devices(dev_eui) ON DELETE CASCADE,
    reading_date DATE NOT NULL,          
    hour SMALLINT CHECK (hour BETWEEN 0 AND 23),
    volume BIGINT NOT NULL,
    source_ts TIMESTAMPTZ,           
    received_at TIMESTAMPTZ DEFAULT now(),
    raw JSONB,
    UNIQUE (dev_eui, reading_date, hour)
);
CREATE INDEX IF NOT EXISTS idx_zenner_dev_date ON zenner_hourly(dev_eui, reading_date);


CREATE TABLE IF NOT EXISTS ingestion_audit (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    raw_id UUID REFERENCES raw_messages(id),
    processed_at TIMESTAMPTZ DEFAULT now(),
    target_table TEXT,
    target_id UUID,
    status TEXT,    
    error TEXT
);

