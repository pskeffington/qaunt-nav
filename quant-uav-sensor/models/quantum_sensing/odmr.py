import numpy as np


def lorentzian_dip(frequency_hz, center_hz, fwhm_hz):
    half_width = 0.5 * fwhm_hz
    detuning = np.asarray(frequency_hz, dtype=float) - center_hz
    return half_width**2 / (detuning**2 + half_width**2)


def lorentzian_dip_slope_per_hz(frequency_hz, center_hz, fwhm_hz):
    half_width = 0.5 * fwhm_hz
    detuning = np.asarray(frequency_hz, dtype=float) - center_hz
    return -2.0 * half_width**2 * detuning / (detuning**2 + half_width**2) ** 2


def odmr_mean_counts(frequency_hz, centers_hz, fwhm_hz, contrast, baseline_counts):
    dip_total = np.zeros(np.shape(frequency_hz), dtype=float)
    for center in centers_hz:
        dip_total = dip_total + lorentzian_dip(frequency_hz, center, fwhm_hz)
    return baseline_counts * (1.0 - contrast * dip_total)
