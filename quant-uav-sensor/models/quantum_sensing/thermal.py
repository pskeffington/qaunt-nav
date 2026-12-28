import math

from .constants import ELECTRON_GYROMAGNETIC_HZ_PER_T, NV_ZFS_TEMPERATURE_SLOPE_HZ_PER_K


def axial_splitting_hz(axial_field_t, strain_e_hz, gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T):
    return 2.0 * math.sqrt(strain_e_hz**2 + (gamma_hz_per_t * axial_field_t) ** 2)


def axial_field_from_splitting_t(splitting_hz, strain_e_hz, gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T):
    radicand = (0.5 * splitting_hz) ** 2 - strain_e_hz**2
    if radicand < 0.0:
        raise ValueError("splitting must exceed twice the strain term")
    return math.sqrt(radicand) / gamma_hz_per_t


def single_line_temperature_field_error_t(
    delta_temperature_k,
    slope_hz_per_k=NV_ZFS_TEMPERATURE_SLOPE_HZ_PER_K,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    return slope_hz_per_k * delta_temperature_k / gamma_hz_per_t


def strain_temperature_field_error_t(
    axial_field_t,
    strain_e_hz,
    strain_slope_hz_per_k,
    delta_temperature_k,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    return -strain_e_hz / (gamma_hz_per_t**2 * axial_field_t) * strain_slope_hz_per_k * delta_temperature_k


def temperature_stability_for_error_k(
    max_field_error_t,
    axial_field_t,
    strain_e_hz,
    strain_slope_hz_per_k,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    sensitivity_t_per_k = abs(strain_e_hz / (gamma_hz_per_t**2 * axial_field_t) * strain_slope_hz_per_k)
    return max_field_error_t / sensitivity_t_per_k
