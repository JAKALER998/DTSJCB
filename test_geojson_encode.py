import hashlib
import json
import unittest
from datetime import datetime, timezone

from geojson_encode import (
    build_geo_payload,
    build_telemetry_bytes,
    canonical_bytes,
    verify_telemetry_bytes,
)


class GeoJsonEncodeTest(unittest.TestCase):
    def test_coordinates_are_lon_lat(self):
        payload = build_geo_payload("ATM-001", 40.7608, -111.8910, "NYCE")
        self.assertEqual(payload["geometry"]["coordinates"], [-111.8910, 40.7608])

    def test_hash_matches_canonical_payload_without_hash_field(self):
        raw = build_telemetry_bytes(
            "ATM-001",
            40.7608,
            -111.8910,
            timestamp_utc=datetime(2026, 3, 1, tzinfo=timezone.utc).isoformat(),
        )
        payload = json.loads(raw)
        expected = payload["properties"]["integrity_hash"]
        stripped = {k: v for k, v in payload.items() if k != "properties"}
        stripped["properties"] = {
            k: v for k, v in payload["properties"].items() if k != "integrity_hash"
        }
        self.assertEqual(
            expected, hashlib.sha256(canonical_bytes(stripped)).hexdigest()
        )

    def test_verify_roundtrip(self):
        raw = build_telemetry_bytes("ATM-002", 48.1374, 11.5755, "NYCE")
        ok, payload = verify_telemetry_bytes(raw)
        self.assertTrue(ok)
        self.assertEqual(payload["properties"]["terminal_id"], "ATM-002")

    def test_verify_detects_tampering(self):
        raw = build_telemetry_bytes("ATM-003", 52.5200, 13.4050, "NYCE")
        payload = json.loads(raw)
        payload["properties"]["terminal_id"] = "ATM-999"
        tampered = json.dumps(payload).encode("utf-8")
        ok, _ = verify_telemetry_bytes(tampered)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
