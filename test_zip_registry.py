import unittest

from zip_registry import (
    ZONE_REGISTRY,
    build_zone_event,
    build_zone_event_bytes,
    get_zone_multiplier,
    set_zone_multiplier,
    verify_telemetry_bytes,
)


class ZipRegistryTest(unittest.TestCase):
    def test_all_requested_zips_present(self):
        for zip_code in ["90210", "10025"] + [
            f"841{number:02d}" for number in range(1, 16)
        ]:
            self.assertIn(zip_code, ZONE_REGISTRY)
            self.assertIn("lat", ZONE_REGISTRY[zip_code])
            self.assertIn("lon", ZONE_REGISTRY[zip_code])

    def test_utah_range_is_salt_lake_city(self):
        for zip_code in [f"841{number:02d}" for number in range(1, 16)]:
            self.assertEqual(ZONE_REGISTRY[zip_code]["state"], "Utah")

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
    unittest.main()
