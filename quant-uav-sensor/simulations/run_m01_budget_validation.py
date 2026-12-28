import csv
import json
import math
from pathlib import Path

import numpy as np

from quantum_sensing import constants
from quantum_sensing.budgets import (
    electrical_power_for_photon_rate_w,
    flight_time_after_payload_min,
    hover_power_ratio,
    photon_rate_for_electrical_power_per_s,
)
from quantum_sensing.ingestion import read_csv_rows
from quantum_sensing.nv_hamiltonian import transition_frequencies_hz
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
from quantum_sensing.shot_noise import field_sensitivity_t_per_rthz, required_photon_rate_per_s
from quantum_sensing.thermal import (
    axial_field_from_splitting_t,
    axial_splitting_hz,
    single_line_temperature_field_error_t,
    strain_temperature_field_error_t,
    temperature_stability_for_error_k,
)
from quantum_sensing.vapor_cell import (
    atom_number,
    larmor_frequency_hz,
    mean_thermal_speed_m_per_s,
    projection_noise_sensitivity_t_per_rthz,
    serf_crossover_field_t,
    spin_exchange_rate_per_s,
)

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
GAMMA = constants.ELECTRON_GYROMAGNETIC_HZ_PER_T
D0 = constants.NV_ZERO_FIELD_SPLITTING_HZ
EARTH = constants.EARTH_FIELD_NOMINAL_T
SLOPE_E = constants.NV_STRAIN_TEMPERATURE_SLOPE_EXAMPLE_HZ_PER_K
CHAINS = {
    "pessimistic": {"quantum_yield": 0.5, "collection_efficiency": 0.01, "absorbed_fraction": 0.5, "wall_plug_efficiency": 0.03},
    "nominal": {"quantum_yield": 0.7, "collection_efficiency": 0.05, "absorbed_fraction": 0.5, "wall_plug_efficiency": 0.05},
    "optimistic": {"quantum_yield": 0.8, "collection_efficiency": 0.2, "absorbed_fraction": 0.8, "wall_plug_efficiency": 0.10},
}
POINTS = [
    {"name": "narrow_high_contrast", "fwhm_hz": 1.0e5, "contrast": 0.10},
    {"name": "moderate", "fwhm_hz": 3.0e5, "contrast": 0.03},
    {"name": "broad_low_contrast", "fwhm_hz": 1.0e6, "contrast": 0.03},
]
TARGETS_T = [1e-12, 3e-12, 1e-11, 1e-10, 1e-9]


def write_csv(name, rows):
    with (RESULTS / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def mixed_field_splitting_check():
    rows = []
    for z_field_t, x_field_t in ((5e-6, 45e-6), (20e-6, 40e-6), (50e-6, 0.0), (1e-6, 50e-6), (0.0, 50e-6)):
        exact = transition_frequencies_hz(np.array([x_field_t, 0.0, z_field_t]))
        exact_splitting = float(exact[1] - exact[0])
        coupling_z = GAMMA * z_field_t
        coupling_x = GAMMA * x_field_t
        approximation = math.sqrt(4.0 * coupling_z**2 + (coupling_x**2 / D0) ** 2)
        rows.append({
            "axial_field_ut": z_field_t * 1e6,
            "transverse_field_ut": x_field_t * 1e6,
            "exact_splitting_hz": exact_splitting,
            "approximation_hz": approximation,
            "relative_difference": exact_splitting / approximation - 1.0 if approximation > 0 else 0.0,
        })
    write_csv("nv_mixed_field_splitting_check.csv", rows)
    return rows


def photon_budget():
    rows = []
    for point in POINTS:
        for target in TARGETS_T:
            rate = required_photon_rate_per_s(target, point["fwhm_hz"], point["contrast"], GAMMA)
            for scenario, chain in CHAINS.items():
                power = electrical_power_for_photon_rate_w(
                    rate, chain["quantum_yield"], chain["collection_efficiency"],
                    chain["absorbed_fraction"], chain["wall_plug_efficiency"],
                )
                rows.append({
                    "operating_point": point["name"],
                    "fwhm_hz": point["fwhm_hz"],
                    "contrast": point["contrast"],
                    "scenario": scenario,
                    "target_t_per_rthz": target,
                    "required_photon_rate_per_s": rate,
                    "electrical_power_w": power,
                })
    write_csv("photon_budget_required_power.csv", rows)


def sensitivity_at_laser_power(power_w=1.5):
    rows = []
    for point in POINTS:
        for scenario, chain in CHAINS.items():
            rate = photon_rate_for_electrical_power_per_s(
                power_w, chain["quantum_yield"], chain["collection_efficiency"],
                chain["absorbed_fraction"], chain["wall_plug_efficiency"],
            )
            rows.append({
                "operating_point": point["name"],
                "scenario": scenario,
                "laser_power_w": power_w,
                "photon_rate_per_s": rate,
                "sensitivity_t_per_rthz": field_sensitivity_t_per_rthz(point["fwhm_hz"], point["contrast"], rate, GAMMA),
            })
    write_csv("sensitivity_at_laser_power.csv", rows)


def thermal_budget():
    rows = []
    for strain in (constants.NV_STRAIN_E_LOW_EXAMPLE_HZ, constants.NV_STRAIN_E_HIGH_EXAMPLE_HZ):
        splitting = axial_splitting_hz(EARTH, strain)
        rows.append({
            "strain_e_mhz": strain / 1e6,
            "splitting_hz": splitting,
            "recovered_over_input": axial_field_from_splitting_t(splitting, strain) / EARTH,
            "strain_error_nt_per_k": strain_temperature_field_error_t(EARTH, strain, SLOPE_E, 1.0) * 1e9,
            "temperature_stability_mk_for_1nt": temperature_stability_for_error_k(1e-9, EARTH, strain, SLOPE_E) * 1e3,
        })
    write_csv("nv_strain_thermal_budget.csv", rows)
    return {"single_line_drift_t_per_k": abs(single_line_temperature_field_error_t(1.0))}


def vapor_cell_study():
    cesium = constants.CESIUM_F4_GYROMAGNETIC_HZ_PER_T
    cases = [
        ("mems_6mm3_example", 6e-3, 1e12, 1e-3),
        ("one_cm3_example", 1.0, 1e13, 1e-3),
        ("dang2010_volume_example", 0.45, 1e14, 1e-2),
    ]
    rows = []
    for name, volume_cm3, density_cm3, t2 in cases:
        atoms = atom_number(density_cm3 * 1e6, volume_cm3 * 1e-6)
        rows.append({
            "case": name,
            "volume_cm3": volume_cm3,
            "density_cm3": density_cm3,
            "t2_s": t2,
            "atom_number": atoms,
            "projection_noise_fT_per_rthz": projection_noise_sensitivity_t_per_rthz(atoms, t2, cesium) * 1e15,
        })
    write_csv("vapor_cell_projection_noise.csv", rows)
    speed = mean_thermal_speed_m_per_s(400.0, constants.RUBIDIUM87_MASS_KG)
    rate = spin_exchange_rate_per_s(1e19, 1.9e-18, speed)
    rubidium = constants.RUBIDIUM87_F2_GYROMAGNETIC_HZ_PER_T
    crossover = serf_crossover_field_t(rate, rubidium)
    return {
        "rb87_larmor_hz_at_earth_field": larmor_frequency_hz(EARTH, rubidium),
        "rb87_spin_exchange_rate_per_s": rate,
        "rb87_serf_crossover_nt": crossover * 1e9,
        "earth_field_over_crossover": EARTH / crossover,
    }


def platform_study():
    current, side = 20.0, 0.075
    moment = loop_dipole_moment_a_m2(current, side * side)
    dipole_rows = []
    for distance in (0.2, 0.4, 0.6, 1.0, 2.0, 3.0, 5.0):
        dipole_rows.append({
            "distance_m": distance,
            "on_axis_dipole_nt": on_axis_dipole_field_t(moment, distance) * 1e9,
            "broadside_dipole_nt": broadside_dipole_field_t(moment, distance) * 1e9,
        })
    write_csv("platform_dipole_fields.csv", dipole_rows)
    biot_rows = []
    for distance in (0.4, 1.0, 3.0):
        numeric = square_loop_axial_field_t(current, side, distance)
        dipole = on_axis_dipole_field_t(moment, distance)
        biot_rows.append({
            "distance_m": distance,
            "biot_savart_nt": numeric * 1e9,
            "dipole_nt": dipole * 1e9,
            "relative_difference": numeric / dipole - 1.0,
        })
    write_csv("platform_biot_savart_check.csv", biot_rows)
    gradient = earth_dipole_radial_gradient_t_per_m(EARTH)
    gradient_rows = []
    for label, value in (("earth_main_field", gradient), ("local_10_nt_per_m", 1e-8), ("local_100_nt_per_m", 1e-7)):
        for displacement in (1e-4, 1e-3):
            gradient_rows.append({
                "case": label,
                "gradient_nt_per_m": value * 1e9,
                "displacement_mm": displacement * 1e3,
                "apparent_error_pt": gradient_induced_error_t(value, displacement) * 1e12,
            })
    write_csv("gradient_vibration_error.csv", gradient_rows)
    attitude_rows = []
    for angle_deg in (0.01, 0.1, 1.0):
        attitude_rows.append({
            "attitude_error_deg": angle_deg,
            "vector_component_error_nt": attitude_induced_vector_error_t(EARTH, math.radians(angle_deg)) * 1e9,
        })
    write_csv("attitude_vector_error.csv", attitude_rows)
    standoffs = {f"{level}_nt": standoff_for_threshold_m(moment, level * 1e-9) for level in (10.0, 2.0, 1.0, 0.1)}
    return {
        "loop_moment_a_m2": moment,
        "on_axis_at_0p4m_nt": on_axis_dipole_field_t(moment, 0.4) * 1e9,
        "standoff_m": standoffs,
        "earth_gradient_nt_per_m": gradient * 1e9,
        "attitude_angle_for_1nt_rad": attitude_angle_for_error_rad(1e-9, EARTH),
    }


def requirement_study():
    rows = []
    for sigma_nt in (0.1, 1.0, 2.0, 10.0):
        for bandwidth in (1.0, 10.0):
            rows.append({
                "survey_noise_nt_rms": sigma_nt,
                "bandwidth_hz": bandwidth,
                "required_eta_pt_per_rthz": sigma_nt * 1e3 / math.sqrt(bandwidth),
            })
    write_csv("sensor_requirement_conversion.csv", rows)


def hover_study():
    return {
        "hover_penalty_ideal": hover_power_ratio(2.0, 0.1, 1.5),
        "hover_penalty_linear": hover_power_ratio(2.0, 0.1, 1.0),
        "flight_time_ideal_min": flight_time_after_payload_min(20.0, 2.0, 0.1, 1.0, 1.5),
        "flight_time_linear_min": flight_time_after_payload_min(20.0, 2.0, 0.1, 1.0, 1.0),
    }


def register_study():
    rows = read_csv_rows(ROOT / "registers" / "allocation_register.csv")
    totals = {}
    for architecture in sorted({row["architecture"] for row in rows}):
        subset = [row for row in rows if row["architecture"] == architecture]
        totals[architecture] = {
            "power_w": sum(float(row["power_w"]) for row in subset),
            "mass_g": sum(float(row["mass_g"]) for row in subset),
            "volume_cm3": sum(float(row["volume_cm3"]) for row in subset),
            "cost_usd": sum(float(row["cost_usd"]) for row in subset),
        }
    return totals


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = {}
    summary["mixed_field_splitting"] = mixed_field_splitting_check()
    photon_budget()
    sensitivity_at_laser_power()
    summary["thermal"] = thermal_budget()
    summary["vapor_cell"] = vapor_cell_study()
    summary["platform"] = platform_study()
    requirement_study()
    summary["hover"] = hover_study()
    summary["allocation_totals"] = register_study()
    (RESULTS / "budget_summary.json").write_text(json.dumps(summary, indent=2, default=float), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=float))


if __name__ == "__main__":
    main()
