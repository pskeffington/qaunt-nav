import math

import numpy as np

from .odmr import lorentzian_dip, lorentzian_dip_slope_per_hz

SLOPE_DIP_FRACTION = 0.75
SLOPE_AMPLITUDE_CONSTANT = 3.0 * math.sqrt(3.0) / 4.0
SHOT_NOISE_CONSTANT = 4.0 / (3.0 * math.sqrt(3.0))


def slope_point_offset_hz(fwhm_hz):
    return fwhm_hz / (2.0 * math.sqrt(3.0))


def maximum_slope_per_hz(fwhm_hz):
    return SLOPE_AMPLITUDE_CONSTANT / fwhm_hz


def frequency_std_hz(fwhm_hz, contrast, total_counts):
    spread = (1.0 - SLOPE_DIP_FRACTION * contrast) / total_counts
    return SHOT_NOISE_CONSTANT * fwhm_hz / contrast * math.sqrt(spread)


def field_sensitivity_t_per_rthz(fwhm_hz, contrast, photon_rate_per_s, gamma_hz_per_t):
    spread = (1.0 - SLOPE_DIP_FRACTION * contrast) / photon_rate_per_s
    return SHOT_NOISE_CONSTANT * fwhm_hz / (gamma_hz_per_t * contrast) * math.sqrt(spread)


def required_photon_rate_per_s(target_t_per_rthz, fwhm_hz, contrast, gamma_hz_per_t):
    prefactor = SHOT_NOISE_CONSTANT * fwhm_hz / (gamma_hz_per_t * contrast)
    return prefactor**2 * (1.0 - SLOPE_DIP_FRACTION * contrast) / target_t_per_rthz**2


def fisher_information_center(frequencies_hz, counts_per_point, fwhm_hz, contrast):
    dip = lorentzian_dip(frequencies_hz, 0.0, fwhm_hz)
    slope = lorentzian_dip_slope_per_hz(frequencies_hz, 0.0, fwhm_hz)
    mean_counts = counts_per_point * (1.0 - contrast * dip)
    derivative = counts_per_point * contrast * slope
    return float(np.sum(derivative**2 / mean_counts))


def two_point_fisher_information(fwhm_hz, contrast, total_counts):
    offset = slope_point_offset_hz(fwhm_hz)
    frequencies = np.array([offset, -offset])
    counts = np.array([total_counts / 2.0, total_counts / 2.0])
    return fisher_information_center(frequencies, counts, fwhm_hz, contrast)


def simulate_two_point_estimates(fwhm_hz, contrast, total_counts, trials, seed):
    generator = np.random.default_rng(seed)
    offset = slope_point_offset_hz(fwhm_hz)
    dips = lorentzian_dip(np.array([offset, -offset]), 0.0, fwhm_hz)
    means = (total_counts / 2.0) * (1.0 - contrast * dips)
    plus = generator.poisson(means[0], size=trials)
    minus = generator.poisson(means[1], size=trials)
    return (plus - minus) / (total_counts * contrast * maximum_slope_per_hz(fwhm_hz))
