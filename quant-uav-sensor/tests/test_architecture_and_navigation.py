import csv
import json
import math
import unittest
from pathlib import Path

import numpy as np

from quantum_sensing.navigation import (
    GridField,
    anomaly_world,
    boustrophedon_waypoints,
    gaussian_random_field,
    grid_bayes_filter,
    polyline_track,
    window_information_matrix,
)
from quantum_sensing.records import config_fingerprint, validate_calibration, validate_measurement
from quantum_sensing.sensors import architecture_from_config, dead_zone_fraction, heading_error_t
from quantum_sensing.uncertainty import monte_carlo_budget, rss_standard_uncertainty_t

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "simulations" / "configs" / "architectures.json").read_text(encoding="utf-8"))
INCLINATION = math.radians(60.0)


class DeadZoneTests(unittest.TestCase):
    def setUp(self):
        self.rb = architecture_from_config("rb", CONFIG["architectures"]["rb87_scalar_qtfm_class"])
        self.nv = architecture_from_config("nv", CONFIG["architectures"]["nv_ensemble_scalar"])

    def test_vertical_mount_avoids_equatorial_dead_zone(self):
        self.assertEqual(dead_zone_fraction(self.rb, INCLINATION, math.radians(10.0), 50000, 1, (0.0, 0.0, 1.0)), 0.0)

    def test_horizontal_mount_has_equatorial_dead_zone_near_analytic_value(self):
        fraction = dead_zone_fraction(self.rb, INCLINATION, math.radians(10.0), 200000, 2, (1.0, 0.0, 0.0))
        analytic = (2.0 / math.pi) * math.asin(math.sin(math.radians(7.0)) / math.cos(INCLINATION))
        self.assertAlmostEqual(fraction, analytic, delta=0.01)

    def test_no_dead_zone_for_nv_scalar(self):
        self.assertEqual(dead_zone_fraction(self.nv, INCLINATION, math.radians(20.0), 50000, 3), 0.0)

    def test_heading_error_form(self):
        self.assertAlmostEqual(float(heading_error_t(1.0, 1.5e-9)), 1.5e-9)
        self.assertAlmostEqual(float(heading_error_t(0.0, 1.5e-9)), -1.5e-9)


class UncertaintyTests(unittest.TestCase):
    def test_monte_carlo_matches_rss_for_normal_terms(self):
        terms = [{"name": "a", "distribution": "normal", "standard_t": 3e-10}, {"name": "b", "distribution": "normal", "standard_t": 4e-10}]
        result = monte_carlo_budget(terms, 400000, 9)
        self.assertAlmostEqual(result["std_t"] / rss_standard_uncertainty_t(terms), 1.0, delta=0.01)

    def test_uniform_bound_converts_to_standard_uncertainty(self):
        terms = [{"name": "h", "distribution": "uniform", "bound_t": math.sqrt(3.0) * 1e-9}]
        self.assertAlmostEqual(rss_standard_uncertainty_t(terms), 1e-9, places=15)


class NavigationTests(unittest.TestCase):
    def test_random_field_amplitude_and_gradient_scale(self):
        field = gaussian_random_field((400, 400), 2.0, 100.0, 10.0, 4)
        self.assertAlmostEqual(float(field.std()), 10.0, places=9)
        gradient = np.gradient(field, 2.0, axis=1).std()
        self.assertTrue(0.4 * 10.0 / 100.0 < gradient < 2.0 * 10.0 / 100.0)

    def test_bilinear_sampling_reproduces_linear_field(self):
        values = np.add.outer(np.arange(50.0), np.zeros(50))
        grid = GridField(values, 2.0)
        self.assertAlmostEqual(float(grid.sample(np.array([[20.0, 30.0]]))[0]), 15.0, places=9)

    def test_track_is_constant_speed(self):
        waypoints = boustrophedon_waypoints((0.0, 0.0), 100.0, 20.0, 2)
        times, positions = polyline_track(waypoints, 2.0, 1.0)
        steps = np.linalg.norm(np.diff(positions, axis=0), axis=1)
        self.assertTrue(np.all(np.abs(steps - 2.0) < 1e-6))

    def test_grid_filter_localises_under_exact_model(self):
        world = anomaly_world((300, 300), 2.0, 80.0, 1e-8, INCLINATION, 21)
        times, positions = polyline_track(boustrophedon_waypoints((100.0, 100.0), 200.0, 40.0, 2), 3.0, 1.0)
        b_hat = world["field_direction"]
        truth = world["scalar"].sample(positions)
        measurements = (truth + 1e-12 * np.random.default_rng(3).standard_normal(len(truth)))[:, None]
        predict = lambda points: world["scalar"].sample(points)[:, None]
        increments = np.diff(positions, axis=0, prepend=positions[:1])
        ins_positions = positions[0] + np.cumsum(np.vstack([np.zeros((1, 2)), increments[1:]]), axis=0)
        estimates = grid_bayes_filter(measurements, np.ones(len(truth), dtype=bool), predict, np.array([[1.0 / (1e-12) ** 2]]), ins_positions, 0.0, 2.0)
        error = np.linalg.norm(estimates - positions, axis=1)
        self.assertLess(float(np.sqrt(np.mean(error[20:] ** 2))), 3.0)
        self.assertAlmostEqual(float(np.linalg.norm(b_hat)), 1.0, places=12)

    def test_window_information_vector_reduces_to_scalar_when_attitude_dominates(self):
        generator = np.random.default_rng(5)
        b_hat = np.array([0.5, 0.0, math.sqrt(0.75)])
        projector = np.eye(3) - np.outer(b_hat, b_hat)
        gradient3 = generator.normal(size=(20, 3, 2))
        scalar_projection = np.einsum("i,wik->wk", b_hat, gradient3)[:, None, :]
        inverse_vector = 1.0e6 * np.outer(b_hat, b_hat) + 1.0e-9 * projector
        information_vector = window_information_matrix(gradient3, inverse_vector)
        information_scalar = window_information_matrix(scalar_projection, np.array([[1.0e6]]))
        self.assertTrue(np.allclose(information_vector, information_scalar, rtol=1e-6, atol=1e-6))


class RecordTests(unittest.TestCase):
    def valid_measurement(self):
        return {"schema_version": "measurement-v1", "record_id": "m1", "sensor_id": "s1", "architecture": "rb87_scalar", "time_utc": "2026-12-27T12:00:00.000000001Z", "time_source": "GNSS_PPS", "field_kind": "total", "field_t": 5.0e-5, "unit": "T", "standard_uncertainty_t": 1.0e-12, "uncertainty_distribution": "normal", "coverage_factor": 1.0, "status": "OK", "calibration_id": "c1", "config_sha256": "0" * 64}

    def test_valid_measurement_passes(self):
        self.assertEqual(validate_measurement(self.valid_measurement()), [])

    def test_invalid_measurement_is_rejected(self):
        record = self.valid_measurement()
        record["standard_uncertainty_t"] = -1.0
        record["status"] = "UNKNOWN"
        errors = validate_measurement(record)
        self.assertIn("standard_uncertainty_t", errors)
        self.assertIn("status", errors)

    def test_calibration_interval_order(self):
        record = {"schema_version": "calibration-v1", "calibration_id": "c1", "sensor_id": "s1", "architecture": "rb87", "procedure_id": "P-001", "reference_instrument": "ref", "valid_from_utc": "2026-12-28T00:00:00Z", "valid_to_utc": "2026-12-27T00:00:00Z", "residual_std_t": 1e-10, "parameters": {}, "config_sha256": "0" * 64}
        self.assertIn("valid_interval_order", validate_calibration(record))

    def test_fingerprint_is_order_independent(self):
        self.assertEqual(config_fingerprint({"a": 1, "b": 2}), config_fingerprint({"b": 2, "a": 1}))


if __name__ == "__main__":
    unittest.main()
