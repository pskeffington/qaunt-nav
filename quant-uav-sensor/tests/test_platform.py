import math
import unittest
from pathlib import Path

from quantum_sensing.budgets import (
    electrical_power_for_photon_rate_w,
    flight_time_after_payload_min,
    hover_power_ratio,
    photon_rate_for_electrical_power_per_s,
)
from quantum_sensing.ingestion import read_csv_rows
from quantum_sensing.platform_interference import (
    attitude_angle_for_error_rad,
    attitude_induced_vector_error_t,
    broadside_dipole_field_t,
    earth_dipole_radial_gradient_t_per_m,
    gradient_induced_error_t,
    loop_dipole_moment_a_m2,
    on_axis_dipole_field_t,
    square_loop_axial_field_t,
    standoff_for_threshold_m,
)

REGISTERS = Path(__file__).resolve().parents[1] / "registers"


class PlatformFieldTests(unittest.TestCase):
    def test_dipole_field_follows_inverse_cube_law(self):
        moment = 0.1
        self.assertAlmostEqual(on_axis_dipole_field_t(moment, 0.5) / on_axis_dipole_field_t(moment, 1.0), 8.0, places=12)
        self.assertAlmostEqual(broadside_dipole_field_t(moment, 0.5) / broadside_dipole_field_t(moment, 1.0), 8.0, places=12)

    def test_biot_savart_square_loop_matches_dipole_far_field(self):
        current, side, distance = 20.0, 0.075, 0.75
        moment = loop_dipole_moment_a_m2(current, side * side)
        ratio = square_loop_axial_field_t(current, side, distance) / on_axis_dipole_field_t(moment, distance)
        self.assertAlmostEqual(ratio, 1.0, delta=0.02)

    def test_standoff_inverts_on_axis_field(self):
        moment = 0.1125
        threshold = 1.0e-9
        distance = standoff_for_threshold_m(moment, threshold)
        self.assertAlmostEqual(on_axis_dipole_field_t(moment, distance) / threshold, 1.0, delta=1e-12)

    def test_twenty_ampere_loop_reproduces_literature_magnitude(self):
        moment = loop_dipole_moment_a_m2(20.0, 0.075**2)
        self.assertAlmostEqual(on_axis_dipole_field_t(moment, 0.4) * 1e9, 351.6, delta=1.0)

    def test_gradient_and_attitude_errors(self):
        self.assertAlmostEqual(gradient_induced_error_t(10e-9, 1e-3) * 1e12, 10.0, delta=1e-9)
        self.assertAlmostEqual(attitude_induced_vector_error_t(50e-6, math.radians(1.0)) * 1e6, 0.8727, delta=1e-3)
        self.assertAlmostEqual(attitude_angle_for_error_rad(1e-9, 50e-6), 2.0e-5, places=10)

    def test_earth_field_gradient_magnitude(self):
        self.assertAlmostEqual(earth_dipole_radial_gradient_t_per_m(50e-6) * 1e9, 0.0235, delta=0.0002)


class BudgetTests(unittest.TestCase):
    def test_hover_penalty_matches_closed_form(self):
        self.assertAlmostEqual(hover_power_ratio(2.0, 0.1), 1.05**1.5 - 1.0, places=12)

    def test_flight_time_reduction(self):
        self.assertAlmostEqual(flight_time_after_payload_min(20.0, 2.0, 0.1, 1.0), 20.0 / 1.05**1.5, places=9)

    def test_photon_power_roundtrip(self):
        rate = 1.0e15
        power = electrical_power_for_photon_rate_w(rate, 0.7, 0.05, 0.5, 0.05)
        recovered = photon_rate_for_electrical_power_per_s(power, 0.7, 0.05, 0.5, 0.05)
        self.assertAlmostEqual(recovered / rate, 1.0, places=12)


class RegisterTests(unittest.TestCase):
    def test_baseline_register_columns(self):
        rows = read_csv_rows(REGISTERS / "baseline_register.csv")
        self.assertGreater(len(rows), 15)
        for column in ("record_id", "record_class", "item", "metric", "unit", "value", "status", "source"):
            self.assertIn(column, rows[0])

    def test_allocation_register_totals_within_targets(self):
        rows = read_csv_rows(REGISTERS / "allocation_register.csv")
        for architecture in {row["architecture"] for row in rows}:
            subset = [row for row in rows if row["architecture"] == architecture]
            self.assertLessEqual(sum(float(row["power_w"]) for row in subset), 5.0)
            self.assertLessEqual(sum(float(row["mass_g"]) for row in subset), 100.0)
            self.assertLessEqual(sum(float(row["volume_cm3"]) for row in subset), 100.0)
            self.assertLessEqual(sum(float(row["cost_usd"]) for row in subset), 500.0)


if __name__ == "__main__":
    unittest.main()
