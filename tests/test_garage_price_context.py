import unittest

from catalog import base_entities
from garage_price_context import PRICES, PRICE_SOURCE, reviewed_price


class GaragePriceContextTests(unittest.TestCase):
    def test_exact_identity_or_raw_price_change_keeps_original(self):
        raw = "Price: $16,800; Parking spots: 1"
        for args in [
            ("garage-010", "safehouse", "Store n’ Bolt", raw),
            ("garage-009", "safehouse", "Another listing", raw),
            ("garage-009", "shop", "Store n’ Bolt", raw),
            ("garage-009", "safehouse", "Store n’ Bolt", "Price: $17,000; Parking spots: 1"),
        ]:
            self.assertIsNone(reviewed_price(*args))
        self.assertIn("$21,000 list price", reviewed_price("garage-009", "safehouse", "Store n’ Bolt", raw))

    def test_each_of_the_eight_has_both_prices_without_reclassifying_map(self):
        rows, pins, _, _ = base_entities(include_legacy=False)
        props = {r["map"]["pin"]: r for r in rows if r["category"] == "properties" and (r.get("map") or {}).get("pin")}
        pin_index = {p["id"]: p for p in pins}
        self.assertEqual(len(PRICES), 8)
        self.assertEqual(sum(r[1] for r in PRICES.values()), 200_000)
        self.assertEqual(sum(r[2] for r in PRICES.values()), 160_000)
        for pin_id, (name, regular, gold) in PRICES.items():
            row, pin = props[pin_id], pin_index[pin_id]
            self.assertEqual(row["name"], name)
            self.assertEqual(row["facets"]["type"], "Garage")
            self.assertEqual(pin["kind"], "safehouse")
            self.assertEqual(pin["description"], row["summary"])
            self.assertIn(f"${regular:,} list price", row["summary"])
            self.assertIn(f"${gold:,} with BuckMe Gold", row["summary"])
            self.assertEqual(pin["reference_source"], PRICE_SOURCE)
            self.assertEqual(pin["source"]["name"], "Open GTA 6 Map")
            self.assertTrue(pin["attribution"]["licence_url"])
        self.assertNotIn("BuckMe Gold", pin_index["garage-010"]["description"])
