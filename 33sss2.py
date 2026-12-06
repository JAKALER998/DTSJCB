import hashlib
import json
import zipfile
import unittest
from typing import Optional, Dict, Any

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    DoubleType,
    ArrayType,
)
from pyspark.sql import functions as F

# External dependencies that must be provided
try:
    from geojson_encode import build_geo_payload, canonical_bytes, verify_telemetry_bytes
except ImportError:
    # Retaining imports as defined in source; external dependency must be provided by user
    pass

# --- Data Representation of Entry structures in PySpark ---

entry_schema = StructType([
    StructField("Name", StringType(), True),
    StructField("Tag", StringType(), True),
    StructField("Method", StringType(), True),
    StructField("URL", StringType(), True),
    StructField("Assertions", IntegerType(), True),
    StructField("Last Status", StringType(), True),
    StructField("Code", IntegerType(), True),
    StructField("TTFB (ms)", IntegerType(), True),
    StructField("Last Run", StringType(), True),
])

entries_data = [
    {
        "Name": "EMERGENCY CASH SUPPORT",
        "Tag": "",
        "Method": "GET",
        "URL": "https://www.visa.com/TAIWAN",
        "Assertions": 1,
        "Last Status": "failing",
        "Code": 404,
        "TTFB (ms)": 131,
        "Last Run": "Dec 5, 16:23",
    },
    {
        "Name": "JACK B. STICKELS",
        "Tag": "CAPCOM-BANK(SNK-BANKING)",
        "Method": "OPTIONS",
        "URL": "https://www.pornhub.com/model",
        "Assertions": 2,
        "Last Status": "error",
        "Code": None,
        "TTFB (ms)": 1,
        "Last Run": "Dec 5, 16:40",
    },
]


def process_entries(spark: SparkSession):
    df = spark.createDataFrame(entries_data, schema=entry_schema)
    # Replicating print loop: entry.name | entry.method | entry.url | status: entry.lastStatus
    for row in df.collect():
        print(f"{row['Name']} | {row['Method']} | {row['URL']} | status: {row['Last Status']}")
    return df


# --- zip_registry.py translated and PySpark integration ---

ZONE_REGISTRY = {
    "90210": {"city": "Beverly Hills", "state": "California", "lat": 34.0901, "lon": -118.4065},
    "10025": {"city": "New York", "state": "New York", "lat": 40.7975, "lon": -73.9683},
    "84101": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7559, "lon": -111.8967},
    "84102": {"city": "Salt Lake City", "state": "Utah", "lat": 40.76, "lon": -111.8627},
    "84103": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7776, "lon": -111.8749},
    "84104": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7499, "lon": -111.926},
    "84105": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7372, "lon": -111.8581},
    "84106": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7056, "lon": -111.8548},
    "84107": {"city": "Salt Lake City", "state": "Utah", "lat": 40.6568, "lon": -111.8904},
    "84108": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7371, "lon": -111.8258},
    "84109": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7043, "lon": -111.8142},
    "84110": {"city": "Salt Lake City", "state": "Utah", "lat": 40.6681, "lon": -111.9083},
    "84111": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7548, "lon": -111.881},
    "84112": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7659, "lon": -111.8403},
    "84113": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7658, "lon": -111.8364},
    "84114": {"city": "Salt Lake City", "state": "Utah", "lat": 40.6681, "lon": -111.9083},
    "84115": {"city": "Salt Lake City", "state": "Utah", "lat": 40.7145, "lon": -111.8931},
}

DEFAULT_ZONE_MULTIPLIER = 1.0
zone_multipliers = {}


def get_zone(zip_code):
    return ZONE_REGISTRY[zip_code]


def set_zone_multiplier(zip_code, multiplier):
    if zip_code not in ZONE_REGISTRY:
        raise KeyError(f"unknown zip code: {zip_code}")
    if multiplier < 0:
        raise ValueError("multiplier must be non-negative")
    zone_multipliers[zip_code] = multiplier


def get_zone_multiplier(zip_code):
    return zone_multipliers.get(zip_code, DEFAULT_ZONE_MULTIPLIER)


def build_zone_event(zip_code, terminal_id, network="NYCE", timestamp_utc=None, amount=None):
    zone = get_zone(zip_code)
    multiplier = get_zone_multiplier(zip_code)
    payload = build_geo_payload(terminal_id, zone["lat"], zone["lon"], network, timestamp_utc)
    payload["properties"]["zip_code"] = zip_code
    payload["properties"]["city"] = zone["city"]
    payload["properties"]["state"] = zone["state"]
    payload["properties"]["zone_multiplier"] = multiplier
    if amount is not None:
        payload["properties"]["amount"] = round(amount * multiplier, 6)
    return payload


def build_zone_event_bytes(zip_code, terminal_id, network="NYCE", timestamp_utc=None, amount=None):
    payload = build_zone_event(zip_code, terminal_id, network, timestamp_utc, amount)
    payload["properties"]["integrity_hash"] = hashlib.sha256(canonical_bytes(payload)).hexdigest()
    return json.dumps(payload).encode("utf-8")


def write_zipped_registry(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("zone_registry.json", json.dumps(ZONE_REGISTRY, sort_keys=True))


def create_zone_registry_dataframe(spark: SparkSession):
    rows = [
        (
            zip_code,
            data["city"],
            data["state"],
            float(data["lat"]),
            float(data["lon"]),
            float(get_zone_multiplier(zip_code)),
        )
        for zip_code, data in ZONE_REGISTRY.items()
    ]
    schema = StructType([
        StructField("zip_code", StringType(), False),
        StructField("city", StringType(), False),
        StructField("state", StringType(), False),
        StructField("lat", DoubleType(), False),
        StructField("lon", DoubleType(), False),
        StructField("zone_multiplier", DoubleType(), False),
    ])
    return spark.createDataFrame(rows, schema=schema)


# --- test_zip_registry.py translated ---

class ZipRegistryTest(unittest.TestCase):
    def test_all_requested_zips_present(self):
        for z in ["90210", "10025"] + [f"841{n:02d}" for n in range(1, 16)]:
            self.assertIn(z, ZONE_REGISTRY)
            self.assertIn("lat", ZONE_REGISTRY[z])
            self.assertIn("lon", ZONE_REGISTRY[z])

    def test_utah_range_is_salt_lake_city(self):
        for z in [f"841{n:02d}" for n in range(1, 16)]:
            self.assertEqual(ZONE_REGISTRY[z]["state"], "Utah")

    def test_event_carries_zone_and_multiplier(self):
        set_zone_multiplier("90210", 2.5)
        payload = build_zone_event("90210", "ATM-001", amount=100.0)
        self.assertEqual(payload["properties"]["zip_code"], "90210")
        self.assertEqual(payload["properties"]["zone_multiplier"], 2.5)
        self.assertEqual(payload["properties"]["amount"], 250.0)

    def test_event_bytes_roundtrip(self):
        raw = build_zone_event_bytes("10025", "ATM-002", amount=50.0)
        ok, payload = verify_telemetry_bytes(raw)
        self.assertTrue(ok)
        self.assertEqual(payload["properties"]["zip_code"], "10025")
        self.assertEqual(payload["geometry"]["coordinates"][0], -73.9683)

    def test_multiplier_default_and_validation(self):
        self.assertEqual(get_zone_multiplier("84115"), 1.0)
        with self.assertRaises(KeyError):
            set_zone_multiplier("99999", 1.0)
        with self.assertRaises(ValueError):
            set_zone_multiplier("84101", -1.0)


if __name__ == "__main__":
    for z in ["90210", "10025", "84101"]:
        try:
            raw = build_zone_event_bytes(z, terminal_id="ATM-001", amount=100.0)
            ok, payload = verify_telemetry_bytes(raw)
            props = payload["properties"]
            print(z, props["city"], props["state"], payload["geometry"]["coordinates"], props["amount"], f"verified={ok}")
        except NameError:
            pass
    unittest.main()
