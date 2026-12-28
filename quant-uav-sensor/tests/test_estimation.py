import math
import unittest

import numpy as np

from quantum_sensing.allan import (
    nonoverlapping_allan_deviation,
    overlapping_allan_deviation,
    white_noise_allan_reference,
)
from quantum_sensing.shot_noise import frequency_std_hz, simulate_two_point_estimates
from quantum_sensing.statistics_design import (
    minimum_sample_size,
    simulated_variance_ratio_power,
    variance_ratio_power,
)


class AllanTests(unittest.TestCase):
    def test_white_noise_allan_deviation_matches_reference(self):
        sample_interval = 0.01
        amplitude = 1.0e-12
        generator = np.random.default_rng(11)
        samples = generator.normal(0.0, amplitude / math.sqrt(2.0 * sample_interval), size=2**20)
        clusters = [1, 2, 4, 8, 16, 32, 64]
        taus, measured = overlapping_allan_deviation(samples, sample_interval, clusters)
        reference = white_noise_allan_reference(amplitude, taus)
        self.assertTrue(np.all(np.abs(measured / reference - 1.0) < 0.03))

    def test_overlapping_and_nonoverlapping_agree_at_unit_cluster(self):
        generator = np.random.default_rng(3)
        samples = generator.normal(size=5000)
        _, overlapping = overlapping_allan_deviation(samples, 1.0, [1])
        _, nonoverlapping = nonoverlapping_allan_deviation(samples, 1.0, [1])
        self.assertAlmostEqual(float(overlapping[0]), float(nonoverlapping[0]), places=12)


class MonteCarloTests(unittest.TestCase):
    def test_two_point_estimator_spread_matches_analytic_bound(self):
        fwhm, contrast, counts = 3.0e5, 0.03, 1.0e9
        estimates = simulate_two_point_estimates(fwhm, contrast, counts, trials=400000, seed=5)
        analytic = frequency_std_hz(fwhm, contrast, counts)
        self.assertAlmostEqual(float(np.std(estimates, ddof=1)) / analytic, 1.0, delta=0.01)


class PowerAnalysisTests(unittest.TestCase):
    def test_analytic_power_matches_simulation(self):
        analytic = variance_ratio_power(20, 2.0)
        simulated = simulated_variance_ratio_power(20, 2.0, trials=200000, seed=9)
        self.assertAlmostEqual(analytic, simulated, delta=0.01)

    def test_larger_effects_need_fewer_trials(self):
        self.assertGreater(minimum_sample_size(2.0), minimum_sample_size(4.0))


if __name__ == "__main__":
    unittest.main()
