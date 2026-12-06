import hashlib
import json
import zipfile

from geojson_encode import build_geo_payload, canonical_bytes, verify_telemetry_bytes

ZONE_REGISTRY = {
    "90210": {
        "city": "Beverly Hills",
        "state": "California",
        "lat": 34.0901,
        "lon": -118.4065,
    },
    "10025": {
        "city": "New York",
        "state": "New York",
        "lat": 40.7975,
        "lon": -73.9683,
    },
    "84101": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7559,
        "lon": -111.8967,
    },
    "84102": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.76,
        "lon": -111.8627,
    },
    "84103": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7776,
        "lon": -111.8749,
    },
    "84104": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7499,
        "lon": -111.926,
    },
    "84105": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7372,
        "lon": -111.8581,
    },
    "84106": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7056,
        "lon": -111.8548,
    },
    "84107": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.6568,
        "lon": -111.8904,
    },
    "84108": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7371,
        "lon": -111.8258,
    },
    "84109": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7043,
        "lon": -111.8142,
    },
    "84110": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.6681,
        "lon": -111.9083,
    },
    "84111": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7548,
        "lon": -111.881,
    },
    "84112": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7659,
        "lon": -111.8403,
    },
    "84113": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7658,
        "lon": -111.8364,
    },
    "84114": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.6681,
        "lon": -111.9083,
    },
    "84115": {
        "city": "Salt Lake City",
        "state": "Utah",
        "lat": 40.7145,
        "lon": -111.8931,
    },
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
    payload = build_geo_payload(
        terminal_id, zone["lat"], zone["lon"], network, timestamp_utc
    )
    payload["properties"]["zip_code"] = zip_code
    payload["properties"]["city"] = zone["city"]
    payload["properties"]["state"] = zone["state"]
    payload["properties"]["zone_multiplier"] = multiplier
    if amount is not None:
        payload["properties"]["amount"] = round(amount * multiplier, 6)
    return payload


def build_zone_event_bytes(
    zip_code, terminal_id, network="NYCE", timestamp_utc=None, amount=None
):
    payload = build_zone_event(zip_code, terminal_id, network, timestamp_utc, amount)
    payload["properties"]["integrity_hash"] = hashlib.sha256(
        canonical_bytes(payload)
    ).hexdigest()
    return json.dumps(payload).encode("utf-8")


def write_zipped_registry(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("zone_registry.json", json.dumps(ZONE_REGISTRY, sort_keys=True))


if __name__ == "__main__":
    for zip_code in ["90210", "10025", "84101"]:
        raw = build_zone_event_bytes(zip_code, terminal_id="ATM-001", amount=100.0)
        ok, payload = verify_telemetry_bytes(raw)
        props = payload["properties"]
        print(
            zip_code,
            props["city"],
            props["state"],
            payload["geometry"]["coordinates"],
            props["amount"],
            f"verified={ok}",
        )
