import math
import unittest

from models import energy_estimate, impulse_estimate, weighted_design_score, sha256_text


class EnergyTests(unittest.TestCase):
    def test_units_and_duration(self):
        result = energy_estimate(3600, 2, 50, 60)
        self.assertEqual(result["mechanical_j"], 7200)
        self.assertEqual(result["electrical_j"], 3600)
        self.assertEqual(result["electrical_wh"], 1)
        self.assertEqual(result["average_power_w"], 1)
        slower = energy_estimate(3600, 2, 50, 120)
        self.assertEqual(slower["electrical_wh"], 1)
        self.assertEqual(slower["average_power_w"], 0.5)

    def test_zero_and_full_efficiency_conserve_energy(self):
        self.assertEqual(energy_estimate(100, 3, 0, 5)["electrical_j"], 0)
        full = energy_estimate(100, 3, 100, 5)
        self.assertEqual(full["mechanical_j"], full["electrical_j"])
        self.assertEqual(energy_estimate(0, 3, 90, 5)["average_power_w"], 0)

    def test_invalid_assumptions(self):
        for args in [(-1, 1, 50, 1), (1.5, 1, 50, 1), (1, -1, 50, 1),
                     (1, 1, 101, 1), (1, 1, 50, 0), (1, 1, 50, -1),
                     (math.inf, 1, 50, 1), (1, math.nan, 50, 1),
                     (True, 1, 50, 1), (1e308, 1e308, 50, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                energy_estimate(*args)


class ImpulseTests(unittest.TestCase):
    def test_direction_and_net_force(self):
        r = impulse_estimate(2, -3, 1, 0.5)
        self.assertEqual(r["impulse_ns"], 8)
        self.assertEqual(r["average_force_n"], 16)
        reverse = impulse_estimate(2, 1, -3, 0.5)
        self.assertEqual(reverse["impulse_ns"], -8)
        self.assertEqual(impulse_estimate(2, 1, 1, 1)["impulse_ns"], 0)

    def test_longer_time_changes_force_not_impulse(self):
        a = impulse_estimate(2, 3, 0, 0.1)
        b = impulse_estimate(2, 3, 0, 0.2)
        self.assertEqual(a["impulse_ns"], b["impulse_ns"])
        self.assertEqual(a["average_force_n"], 2 * b["average_force_n"])

    def test_invalid_values(self):
        for args in [(0, 0, 1, 1), (-1, 0, 1, 1), (1, 0, 1, 0),
                     (1, math.inf, 1, 1), (1, 0, math.nan, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                impulse_estimate(*args)


class DesignTests(unittest.TestCase):
    def test_weights_and_scale_invariance(self):
        ratings = {"comfort": 5, "space": 1}
        self.assertEqual(weighted_design_score(ratings, {"comfort": 3, "space": 1}), 4)
        self.assertEqual(weighted_design_score(ratings, {"comfort": 30, "space": 10}), 4)
        self.assertEqual(weighted_design_score(ratings, {"comfort": 0, "space": 5}), 1)

    def test_large_weights(self):
        self.assertEqual(weighted_design_score({"a": 5, "b": 1}, {"a": 1e308, "b": 1e308}), 3)

    def test_invalid_ratings_or_weights(self):
        for ratings, weights in [({}, {}), ({"a": 2}, {"b": 1}),
                                 ({"a": 6}, {"a": 1}), ({"a": -1}, {"a": 1}),
                                 ({"a": 1}, {"a": 0}), ({"a": 1}, {"a": -1}),
                                 ({"a": math.nan}, {"a": 1})]:
            with self.subTest(ratings=ratings, weights=weights), self.assertRaises(ValueError):
                weighted_design_score(ratings, weights)


class HashTests(unittest.TestCase):
    def test_known_digest_and_changed_message(self):
        self.assertEqual(sha256_text("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertNotEqual(sha256_text("걸음 100"), sha256_text("걸음 101"))
        self.assertEqual(sha256_text("걸음 100"), sha256_text("걸음 100"))


if __name__ == "__main__":
    unittest.main()
