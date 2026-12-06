import hashlib
import json
import uuid
from datetime import datetime, timezone


def build_geo_payload(terminal_id, lat, lon, network, timestamp_utc=None):
    timestamp = timestamp_utc or datetime.now(timezone.utc).isoformat()
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "terminal_id": terminal_id,
            "vendor": "HYOSUNG",
            "network": network,
            "timestamp": timestamp,
        },
    }


def canonical_bytes(payload):
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


def build_telemetry_bytes(terminal_id, lat, lon, network="NYCE", timestamp_utc=None):
    payload = build_geo_payload(terminal_id, lat, lon, network, timestamp_utc)
    integrity_hash = hashlib.sha256(canonical_bytes(payload)).hexdigest()
    payload["properties"]["integrity_hash"] = integrity_hash
    return json.dumps(payload).encode("utf-8")


def verify_telemetry_bytes(raw_bytes):
    payload = json.loads(raw_bytes.decode("utf-8"))
    properties = dict(payload["properties"])
    expected_hash = properties.pop("integrity_hash")
    check_payload = dict(payload)
    check_payload["properties"] = properties
    actual_hash = hashlib.sha256(canonical_bytes(check_payload)).hexdigest()
    return actual_hash == expected_hash, payload


def new_event_id():
    return str(uuid.uuid4())


if __name__ == "__main__":
    raw = build_telemetry_bytes(terminal_id="ATM-001", lat=40.7608, lon=-111.8910)
    print(f"Byte length: {len(raw)}")
    print(f"Byte output: {raw.decode('utf-8')}")
    ok, payload = verify_telemetry_bytes(raw)
    print(f"Integrity verified: {ok}")
