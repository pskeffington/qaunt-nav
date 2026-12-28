import csv
import json
import math
import unittest
from pathlib import Path

from quantum_sensing.navigation import anomaly_world, boustrophedon_waypoints, estimator_vector, GridField, polyline_track, simulate_and_estimate, burn_in_rms
from quantum_sensing.sensors import architecture_from_config, dead_zone_fraction

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = json.loads((ROOT / "validation" / "golden_values.json").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "simulations" / "configs" / "architectures.json").read_text(encoding="utf-8"))


class RegressionTests(unittest.TestCase):
    def test_dead_zone_fraction_matches_golden(self):
        arch = architecture_from_config("rb", CONFIG["architectures"]["rb87_scalar_qtfm_class"])
        value = dead_zone_fraction(arch, math.radians(60.0), math.radians(10.0), 200000, 2, (1.0, 0.0, 0.0))
        self.assertAlmostEqual(value, GOLDEN["rb87_horizontal_10deg"], delta=0.003)

    def test_budget_rss_matches_golden(self):
        summary = json.loads((ROOT / "results" / "architecture_summary.json").read_text(encoding="utf-8"))["summary"]
        for name, value in GOLDEN["budget_rss_nt"].items():
            self.assertAlmostEqual(summary[name]["rss_nt"], value, places=5)

    def test_reproduction_summary_matches_golden(self):
        summary = json.loads((ROOT / "validation" / "reproduction_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary, GOLDEN["reproduction_summary"])

    def test_single_trial_navigation_matches_golden(self):
        world = anomaly_world((600, 600), 2.0, 150.0, 1.0e-8, math.radians(60.0), 20261227)
        vector_estimator = estimator_vector(world["vector"], 2.0, 8.0, 1.0e-9, 20261227 + 60)
        direction = world["field_direction"]
        projected = sum(direction[i] * vector_estimator.components[i].values for i in range(3))
        estimator = {"scalar": GridField(projected, 2.0), "vector": vector_estimator}
        times, positions = polyline_track(boustrophedon_waypoints((100.0, 100.0), 300.0, 60.0, 2), 3.0, 1.0)
        setting = dict(CONFIG["architectures"]["rb87_scalar_qtfm_class"])
        setting = {"mode": "scalar", "noise_1s_t": 1.0e-12, "bias_sd_t": 3.2e-10, "dropout": 0.0, "attitude_sd_rad": 0.0, "ins_sd_m_per_sqrt_s": 1.0, "platform_sd_t": 5.0e-10, "platform_tau_s": 20.0, "diurnal_sd_t": 5.0e-10}
        result = simulate_and_estimate(setting, world, estimator, times, positions, 5.0e-5, math.radians(60.0), 20261227 + 17, 1500, 5.0)
        self.assertAlmostEqual(burn_in_rms(result["pf_error_m"], 30), GOLDEN["rb87_single_trial_grid_rms_m"], delta=1e-3)


if __name__ == "__main__":
    unittest.main()
