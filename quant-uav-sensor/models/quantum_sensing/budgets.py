from .constants import GREEN_PHOTON_ENERGY_J


def electrical_power_for_photon_rate_w(
    photon_rate_per_s,
    quantum_yield,
    collection_efficiency,
    absorbed_fraction,
    wall_plug_efficiency,
    photon_energy_j=GREEN_PHOTON_ENERGY_J,
):
    chain = quantum_yield * collection_efficiency * absorbed_fraction * wall_plug_efficiency
    return photon_rate_per_s * photon_energy_j / chain


def photon_rate_for_electrical_power_per_s(
    power_w,
    quantum_yield,
    collection_efficiency,
    absorbed_fraction,
    wall_plug_efficiency,
    photon_energy_j=GREEN_PHOTON_ENERGY_J,
):
    chain = quantum_yield * collection_efficiency * absorbed_fraction * wall_plug_efficiency
    return power_w * chain / photon_energy_j


def hover_power_ratio(mass_kg, added_mass_kg, exponent=1.5):
    return (1.0 + added_mass_kg / mass_kg) ** exponent - 1.0


def flight_time_after_payload_min(flight_time_min, mass_kg, added_mass_kg, hover_fraction, exponent=1.5):
    return flight_time_min / (1.0 + hover_fraction * hover_power_ratio(mass_kg, added_mass_kg, exponent))
