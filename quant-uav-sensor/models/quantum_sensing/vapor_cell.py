import math

from .constants import BOLTZMANN_CONSTANT_J_PER_K


def atom_number(density_per_m3, volume_m3):
    return density_per_m3 * volume_m3


def projection_noise_sensitivity_t_per_rthz(atom_count, transverse_coherence_time_s, gyromagnetic_hz_per_t):
    return 1.0 / (2.0 * math.pi * gyromagnetic_hz_per_t * math.sqrt(atom_count * transverse_coherence_time_s))


def larmor_frequency_hz(field_t, gyromagnetic_hz_per_t):
    return gyromagnetic_hz_per_t * field_t


def mean_thermal_speed_m_per_s(temperature_k, atomic_mass_kg):
    return math.sqrt(8.0 * BOLTZMANN_CONSTANT_J_PER_K * temperature_k / (math.pi * atomic_mass_kg))


def spin_exchange_rate_per_s(density_per_m3, cross_section_m2, mean_speed_m_per_s):
    return density_per_m3 * cross_section_m2 * mean_speed_m_per_s


def serf_crossover_field_t(spin_exchange_rate_value_per_s, gyromagnetic_hz_per_t):
    return spin_exchange_rate_value_per_s / (2.0 * math.pi * gyromagnetic_hz_per_t)


def heater_power_w(temperature_rise_k, thermal_conductance_w_per_k):
    return thermal_conductance_w_per_k * temperature_rise_k
