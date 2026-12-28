import math
import unittest

import numpy as np

from quantum_sensing import constants
from quantum_sensing.nv_hamiltonian import (
    axial_transition_frequencies_hz,
    transition_frequencies_hz,
    transverse_closed_form_transitions_hz,
)
from quantum_sensing.odmr import lorentzian_dip_slope_per_hz
from quantum_sensing.shot_noise import (
    field_sensitivity_t_per_rthz,
    frequency_std_hz,
    maximum_slope_per_hz,
    required_photon_rate_per_s,
    two_point_fisher_information,
)
from quantum_sensing.thermal import (
    axial_field_from_splitting_t,
    axial_splitting_hz,
    single_line_temperature_field_error_t,
    strain_temperature_field_error_t,
)

GAMMA = constants.ELECTRON_GYROMAGNETIC_HZ_PER_T
D0 = constants.NV_ZERO_FIELD_SPLITTING_HZ


class NvHamiltonianTests(unittest.TestCase):
    def test_axial_transitions_match_exact_diagonalization(self):
        worst = 0.0
        for strain in (0.0, 4.0e6, 11.0e6):
            for b_z in np.linspace(-100e-6, 100e-6, 81):
                exact = transition_frequencies_hz(np.array([0.0, 0.0, b_z]), strain_e_hz=strain)
                analytic = axial_transition_frequencies_hz(b_z, strain_e_hz=strain)
                worst = max(worst, float(np.max(np.abs(exact - analytic))))
        self.assertLess(worst, 1e-3)

    def test_transverse_closed_form_matches_exact_diagonalization(self):
        worst = 0.0
        for b_perp in np.linspace(1e-6, 200e-6, 40):
            exact = transition_frequencies_hz(np.array([b_perp, 0.0, 0.0]))
            closed = transverse_closed_form_transitions_hz(b_perp)
            worst = max(worst, float(np.max(np.abs(exact - closed))))
        self.assertLess(worst, 1e-3)

    def test_transverse_splitting_scales_quadratically(self):
        b_perp = 10e-6
        exact = transition_frequencies_hz(np.array([b_perp, 0.0, 0.0]))
        self.assertAlmostEqual((exact[1] - exact[0]) / ((GAMMA * b_perp) ** 2 / D0), 1.0, delta=1e-3)

    def test_zero_field_splitting_cancels_temperature_shift(self):
        splittings = []
        for shift in (-5.0e6, 0.0, 5.0e6):
            exact = transition_frequencies_hz(
                np.array([0.0, 0.0, 50e-6]), strain_e_hz=4.0e6, zero_field_splitting_hz=D0 + shift
            )
            splittings.append(exact[1] - exact[0])
        self.assertLess(max(splittings) - min(splittings), 1e-3)

    def test_strain_drift_error_matches_finite_difference(self):
        field = 50e-6
        strain = 4.0e6
        measured = axial_splitting_hz(field, strain)
        step = 10.0
        lower = axial_field_from_splitting_t(measured, strain - step)
        upper = axial_field_from_splitting_t(measured, strain + step)
        numeric = (upper - lower) / (2.0 * step)
        analytic = -strain / (GAMMA**2 * field)
        self.assertAlmostEqual(numeric / analytic, 1.0, delta=1e-6)

    def test_strain_temperature_error_value(self):
        error = strain_temperature_field_error_t(50e-6, 4.0e6, -0.4e3, 1.0)
        self.assertAlmostEqual(abs(error) * 1e9, 40.74, delta=0.05)

    def test_single_line_temperature_error_value(self):
        error = single_line_temperature_field_error_t(1.0)
        self.assertAlmostEqual(abs(error) * 1e6, 2.648, delta=0.002)


class ShotNoiseTests(unittest.TestCase):
    def test_lorentzian_maximum_slope_matches_analytic_constant(self):
        fwhm = 2.0e5
        frequencies = np.linspace(-fwhm, fwhm, 2000001)
        slope = np.abs(lorentzian_dip_slope_per_hz(frequencies, 0.0, fwhm))
        self.assertAlmostEqual(float(np.max(slope)) / maximum_slope_per_hz(fwhm), 1.0, delta=1e-6)

    def test_two_point_fisher_bound_reproduces_closed_form(self):
        fwhm, contrast, counts = 3.0e5, 0.03, 1.0e9
        bound = 1.0 / math.sqrt(two_point_fisher_information(fwhm, contrast, counts))
        self.assertAlmostEqual(bound / frequency_std_hz(fwhm, contrast, counts), 1.0, delta=1e-9)

    def test_required_photon_rate_inverts_sensitivity(self):
        fwhm, contrast = 3.0e5, 0.03
        for target in (1e-12, 1e-11, 1e-10):
            rate = required_photon_rate_per_s(target, fwhm, contrast, GAMMA)
            achieved = field_sensitivity_t_per_rthz(fwhm, contrast, rate, GAMMA)
            self.assertAlmostEqual(achieved / target, 1.0, delta=1e-9)


class TetrahedralTests(unittest.TestCase):
    def test_tetrahedral_frame_identity(self):
        axes = np.array([[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]], dtype=float) / math.sqrt(3.0)
        self.assertTrue(np.allclose(axes.T @ axes, (4.0 / 3.0) * np.eye(3)))

    def test_tetrahedral_magnitude_recovery(self):
        axes = np.array([[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]], dtype=float) / math.sqrt(3.0)
        generator = np.random.default_rng(7)
        for _ in range(200):
            field = generator.normal(size=3)
            field = field / np.linalg.norm(field) * 50e-6
            projections = axes @ field
            estimate = math.sqrt(0.75 * float(np.sum(projections**2)))
            self.assertAlmostEqual(estimate / 50e-6, 1.0, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
