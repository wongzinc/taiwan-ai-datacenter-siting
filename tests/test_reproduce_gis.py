"""Synthetic fixtures only; no research facility coordinates."""
import unittest
from scripts.reproduce_gis import (calculate, compare_distances, compare_metrics,
                                   included_facilities)


class TestGIS(unittest.TestCase):
    def setUp(self):
        self.parks = [dict(park_id="TEST", longitude=0, latitude=0)]
        self.audit = [
            dict(id="A", name="Synthetic A", longitude=0.05, latitude=0, include="True"),
            dict(id="B", name="Synthetic B", longitude=0.15, latitude=0, include="True"),
            dict(id="C", name="Synthetic C", longitude=1, latitude=0, include="True"),
            dict(id="D", name="Excluded", longitude=0, latitude=0, include="False"),
        ]

    def test_wgs84_and_radius_counts(self):
        a = included_facilities(self.audit)
        distances, metrics, details = calculate(self.parks, a)
        self.assertEqual(len(distances), 3)
        self.assertAlmostEqual(distances[2]["distance_km"], 111.31949079327357, places=9)
        self.assertAlmostEqual(metrics[0]["distance_km"], 5.56597453966368, places=9)
        self.assertEqual([metrics[0][f"count_{r}km"] for r in (10, 20, 30, 50)], [1, 2, 2, 2])
        self.assertEqual(details[0]["nearest_id"], "A")
        compare_metrics(metrics, metrics)
        self.assertEqual(compare_distances(distances, list(reversed(distances))), 0)

    def test_bad_reference(self):
        d, m, _ = calculate(self.parks, included_facilities(self.audit))
        bad = [dict(m[0], count_10km=3)]
        with self.assertRaises(ValueError):
            compare_metrics(m, bad)
        with self.assertRaises(ValueError):
            compare_distances(d, d[:-1])

    def test_invalid_audit(self):
        with self.assertRaises(ValueError):
            included_facilities(self.audit + [self.audit[0]])
        with self.assertRaises(ValueError):
            included_facilities([dict(self.audit[0], include="unknown")])
        with self.assertRaises(ValueError):
            included_facilities([dict(self.audit[0], latitude=91)])


if __name__ == "__main__":
    unittest.main()
