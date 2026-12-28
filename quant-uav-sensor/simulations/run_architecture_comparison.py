import csv
import json
import math
import platform
from pathlib import Path

import numpy as np
import scipy

from quantum_sensing import constants
from quantum_sensing.budgets import photon_rate_for_electrical_power_per_s
from quantum_sensing.sensors import architecture_from_config, dead_zone_fraction, heading_residual_statistics
from quantum_sensing.shot_noise import field_sensitivity_t_per_rthz
from quantum_sensing.uncertainty import monte_carlo_budget, rss_standard_uncertainty_t, variance_shares

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "simulations" / "configs" / "architectures.json").read_text(encoding="utf-8"))
ENV = CONFIG["environment"]
COMMON = ENV["common_terms"]
INCLINATION = math.radians(ENV["inclination_deg"])
FIELD = ENV["field_t"]
HALF_WIDTH = math.radians(ENV["attitude_halfwidth_deg"])
BW = ENV["measurement_bandwidth_hz"]
SEED = ENV["seed"]
REQUIREMENT_T = 1.0e-10


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def nv_consistency_check():
    chain = {"quantum_yield": 0.7, "collection_efficiency": 0.05, "absorbed_fraction": 0.5, "wall_plug_efficiency": 0.05}
    rate = photon_rate_for_electrical_power_per_s(1.5, chain["quantum_yield"], chain["collection_efficiency"], chain["absorbed_fraction"], chain["wall_plug_efficiency"])
    single_line = field_sensitivity_t_per_rthz(3.0e5, 0.03, rate, constants.ELECTRON_GYROMAGNETIC_HZ_PER_T)
    derived = single_line * constants.NITROGEN14_HYPERFINE_LINE_COUNT
    stored = CONFIG["architectures"]["nv_ensemble_scalar"]["noise_density_t_per_rthz"]
    return {"single_line_t_per_rthz": single_line, "with_hyperfine_t_per_rthz": derived, "stored_t_per_rthz": stored, "relative_difference": stored / derived - 1.0}


def build_architectures():
    return {name: architecture_from_config(name, mapping) for name, mapping in CONFIG["architectures"].items()}


def budget_terms(arch):
    terms = []
    terms.append({"name": "sensor_noise_10Hz", "distribution": "normal", "standard_t": arch.noise_density_t_per_rthz * math.sqrt(BW), "basis": "density x sqrt(bandwidth)"})
    if arch.heading_amplitude_t > 0.0:
        stats = heading_residual_statistics(arch.heading_amplitude_t, INCLINATION, HALF_WIDTH, ENV["dead_zone_samples"], SEED, arch.mount_axis)
        terms.append({"name": "heading_residual_after_mean_calibration", "distribution": "normal", "standard_t": stats["std_about_mean_t"], "basis": "cos(2 alpha) model over attitude envelope"})
    if arch.attitude_sigma_rad > 0.0:
        terms.append({"name": "attitude_error_orthogonal_to_field", "distribution": "normal", "standard_t": FIELD * arch.attitude_sigma_rad, "basis": "|B| x sigma_attitude"})
    terms.append({"name": "absolute_scale_residual", "distribution": "normal", "standard_t": arch.absolute_scale_residual_t, "basis": arch.basis.get("absolute_scale_residual_t", "")})
    terms.append({"name": "thermal_drift", "distribution": "normal", "standard_t": abs(arch.thermal_coefficient_t_per_k) * arch.thermal_residual_k, "basis": "coefficient x residual temperature"})
    terms.append({"name": "calibration_residual", "distribution": "normal", "standard_t": arch.calibration_residual_t, "basis": arch.basis.get("calibration_residual_t", "")})
    return terms


def common_terms():
    gradient_error = COMMON["vibration_gradient_t_per_m"] * COMMON["vibration_displacement_m"]
    return [
        {"name": "platform_interference_residual", "distribution": "normal", "standard_t": COMMON["platform_residual_t"], "basis": "ESTIMATE after compensation (to be measured in M04)"},
        {"name": "diurnal_residual_after_base_correction", "distribution": "normal", "standard_t": COMMON["diurnal_residual_t"], "basis": "ESTIMATE; quiet-day variation tens of nT (verified source)"},
        {"name": "vibration_gradient_error", "distribution": "normal", "standard_t": gradient_error, "basis": "gradient x displacement (ESTIMATE)"},
    ]


def main():
    out = ROOT / "results"
    architecture_dir = ROOT / "architecture"
    figures = ROOT / "figures"
    out.mkdir(exist_ok=True)
    architecture_dir.mkdir(exist_ok=True)
    architectures = build_architectures()
    consistency = nv_consistency_check()
    if abs(consistency["relative_difference"]) > 0.01:
        raise SystemExit("NV noise density inconsistent with derivation")

    dead_rows = []
    for name, arch in architectures.items():
        for mount_label, mount in (("vertical_down", [0.0, 0.0, 1.0]), ("horizontal_forward", [1.0, 0.0, 0.0])):
            for halfwidth_deg in (5.0, 10.0, 20.0):
                fraction = dead_zone_fraction(arch, INCLINATION, math.radians(halfwidth_deg), ENV["dead_zone_samples"], SEED, mount_axis=mount)
                dead_rows.append({"architecture": name, "mount": mount_label, "attitude_halfwidth_deg": halfwidth_deg, "dead_zone_fraction": fraction})
    write_rows(out / "dead_zone_fractions.csv", dead_rows)

    heading_rows = []
    for halfwidth_deg in (5.0, 10.0, 20.0):
        for mount_label, mount in (("vertical_down", [0.0, 0.0, 1.0]), ("horizontal_forward", [1.0, 0.0, 0.0])):
            stats = heading_residual_statistics(1.5e-9, INCLINATION, math.radians(halfwidth_deg), ENV["dead_zone_samples"], SEED, mount)
            heading_rows.append({"attitude_halfwidth_deg": halfwidth_deg, "mount": mount_label, "heading_amplitude_nt": 1.5, "mean_nt": stats["mean_t"] * 1e9, "std_about_mean_nt": stats["std_about_mean_t"] * 1e9, "peak_to_peak_nt": stats["peak_to_peak_t"] * 1e9})
    write_rows(out / "heading_residual_rb87.csv", heading_rows)

    budget_rows = []
    summary = {}
    for name, arch in architectures.items():
        terms = budget_terms(arch) + common_terms()
        mc = monte_carlo_budget(terms, ENV["monte_carlo_samples"], SEED)
        shares = variance_shares(terms)
        architecture_only = [t for t in terms if t["name"] not in {"platform_interference_residual", "diurnal_residual_after_base_correction", "vibration_gradient_error"}]
        architecture_rss = rss_standard_uncertainty_t(architecture_only)
        allowance = math.sqrt(max(REQUIREMENT_T**2 - architecture_rss**2, 0.0))
        summary[name] = {"rss_nt": rss_standard_uncertainty_t(terms) * 1e9, "monte_carlo_rms_nt": mc["rms_t"] * 1e9, "monte_carlo_p95_nt": mc["p95_abs_t"] * 1e9, "architecture_only_rss_nt": architecture_rss * 1e9, "common_allowance_nt": allowance * 1e9, "meets_0p1_nt": rss_standard_uncertainty_t(terms) <= REQUIREMENT_T}
        for term in terms:
            budget_rows.append({"architecture": name, "term": term["name"], "distribution": term["distribution"], "standard_uncertainty_nt": term["standard_t"] * 1e9, "variance_share": shares[term["name"]], "basis": term.get("basis", "")})
        budget_rows.append({"architecture": name, "term": "TOTAL_RSS", "distribution": "combined", "standard_uncertainty_nt": rss_standard_uncertainty_t(terms) * 1e9, "variance_share": 1.0, "basis": "root-sum-square of independent terms"})
    write_rows(architecture_dir / "uncertainty_budget.csv", budget_rows)
    summary["allowance_note"] = "A common residual allowance exists only if architecture-only RSS is below 0.1 nT; otherwise the requirement cannot be met by common-term reduction alone"

    scale_rows = [
        {"risk": "Rb-87 Landé-based scale with Cs-analogue offset (0.129 %)", "architecture": "rb87_scalar_qtfm_class", "relative": 0.00129, "field_nt": 0.00129 * FIELD * 1e9},
        {"risk": "NV free-electron g used instead of literature g=2.0028", "architecture": "nv_ensemble_scalar", "relative": constants.NV_GYROMAGNETIC_LITERATURE_HZ_PER_T / constants.ELECTRON_GYROMAGNETIC_HZ_PER_T - 1.0, "field_nt": (constants.NV_GYROMAGNETIC_LITERATURE_HZ_PER_T / constants.ELECTRON_GYROMAGNETIC_HZ_PER_T - 1.0) * FIELD * 1e9},
        {"risk": "NV literature g uncertainty (2.0028 plus or minus 0.0003)", "architecture": "nv_ensemble_scalar", "relative": constants.NV_G_FACTOR_LITERATURE_STANDARD_UNCERTAINTY / constants.NV_G_FACTOR_LITERATURE, "field_nt": constants.NV_G_FACTOR_LITERATURE_STANDARD_UNCERTAINTY / constants.NV_G_FACTOR_LITERATURE * FIELD * 1e9},
    ]
    write_rows(out / "uncalibrated_scale_risks.csv", scale_rows)

    swap_rows = []
    for name, arch in architectures.items():
        swap_rows.append({"architecture": name, "mass_g": arch.mass_g, "mass_target_g": 100.0, "mass_status": "PASS" if arch.mass_g <= 100.0 else "FAIL", "power_w": arch.power_w, "power_target_w": 2.0, "power_status": "PASS" if arch.power_w <= 2.0 else "FAIL", "noise_rms_10Hz_pt": arch.noise_density_t_per_rthz * 1e12 * math.sqrt(BW), "noise_density_pt_per_rthz": arch.noise_density_t_per_rthz * 1e12, "noise_target_pt_per_rthz": 32.0, "noise_status": "PASS" if arch.noise_density_t_per_rthz * 1e12 <= 32.0 else "FAIL", "survey_uncertainty_nt": summary[name]["rss_nt"], "survey_status": "PASS" if summary[name]["meets_0p1_nt"] else "FAIL", "verification": "MANUFACTURER_SPEC or DERIVED or ESTIMATE per architecture/component_register.csv"})
    write_rows(out / "swap_target_check.csv", swap_rows)

    provenance = {"numpy": np.__version__, "scipy": scipy.__version__, "python": platform.python_version(), "nv_consistency": consistency, "summary": summary}
    (out / "architecture_summary.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    print(json.dumps(provenance, indent=2))


if __name__ == "__main__":
    main()
