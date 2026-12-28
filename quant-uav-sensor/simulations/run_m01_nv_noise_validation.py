import csv
import json
import platform
from pathlib import Path

import numpy as np
import scipy

from quantum_sensing import constants
from quantum_sensing.allan import nonoverlapping_allan_deviation, overlapping_allan_deviation, white_noise_allan_reference
from quantum_sensing.nv_hamiltonian import (
    axial_transition_frequencies_hz,
    transition_frequencies_hz,
    transverse_closed_form_transitions_hz,
)
from quantum_sensing.shot_noise import (
    field_sensitivity_t_per_rthz,
    fisher_information_center,
    frequency_std_hz,
    simulate_two_point_estimates,
    two_point_fisher_information,
)
from quantum_sensing.statistics_design import minimum_sample_size, simulated_variance_ratio_power, variance_ratio_power

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SEED = 20261227
GAMMA = constants.ELECTRON_GYROMAGNETIC_HZ_PER_T
D0 = constants.NV_ZERO_FIELD_SPLITTING_HZ
EARTH = constants.EARTH_FIELD_NOMINAL_T
AXES = np.array([[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]], dtype=float) / np.sqrt(3.0)


def write_csv(name, rows):
    with (RESULTS / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def axial_check():
    worst = 0.0
    rows = []
    for strain in (0.0, constants.NV_STRAIN_E_LOW_EXAMPLE_HZ, constants.NV_STRAIN_E_HIGH_EXAMPLE_HZ):
        for b_z in np.linspace(-100e-6, 100e-6, 41):
            exact = transition_frequencies_hz(np.array([0.0, 0.0, b_z]), strain_e_hz=strain)
            analytic = axial_transition_frequencies_hz(b_z, strain_e_hz=strain)
            error = float(np.max(np.abs(exact - analytic)))
            worst = max(worst, error)
            rows.append({"strain_e_mhz": strain / 1e6, "axial_field_ut": b_z * 1e6, "exact_low_hz": exact[0], "exact_high_hz": exact[1], "max_abs_error_hz": error})
    write_csv("nv_axial_exact_vs_analytic.csv", rows)
    return worst


def transverse_check():
    rows = []
    for b_perp in (10e-6, 50e-6, 100e-6):
        exact = transition_frequencies_hz(np.array([b_perp, 0.0, 0.0]))
        closed = transverse_closed_form_transitions_hz(b_perp)
        rows.append({
            "transverse_field_ut": b_perp * 1e6,
            "splitting_hz": float(exact[1] - exact[0]),
            "closed_form_max_error_hz": float(np.max(np.abs(exact - closed))),
            "quadratic_leading_term_hz": (GAMMA * b_perp) ** 2 / D0,
            "apparent_axial_field_nt": float((exact[1] - exact[0]) / (2.0 * GAMMA) * 1e9),
        })
    write_csv("nv_transverse_bias.csv", rows)
    return rows


def tetrahedral_study(samples=2000):
    generator = np.random.default_rng(SEED)
    directions = generator.normal(size=(samples, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, np.newaxis]
    errors = np.empty(samples)
    for index, direction in enumerate(directions):
        field = EARTH * direction
        squared_sum = 0.0
        for axis in AXES:
            axial = float(field @ axis)
            transverse = float(np.sqrt(max(EARTH**2 - axial**2, 0.0)))
            exact = transition_frequencies_hz(np.array([transverse, 0.0, axial]))
            squared_sum += (exact[1] - exact[0]) ** 2
        errors[index] = np.sqrt(3.0 * squared_sum) / (4.0 * GAMMA) - EARTH
    return {
        "trials": samples,
        "truth_nt": EARTH * 1e9,
        "mean_error_nt": float(np.mean(errors)) * 1e9,
        "rms_error_nt": float(np.sqrt(np.mean(errors**2))) * 1e9,
        "max_abs_error_nt": float(np.max(np.abs(errors))) * 1e9,
    }


def shot_noise_grid():
    rows = []
    for fwhm in (1e5, 3e5, 1e6):
        for contrast in (0.01, 0.03, 0.1):
            for rate in (1e10, 1e12, 1e14, 1e16):
                rows.append({
                    "fwhm_hz": fwhm,
                    "contrast": contrast,
                    "photon_rate_per_s": rate,
                    "sensitivity_t_per_rthz": field_sensitivity_t_per_rthz(fwhm, contrast, rate, GAMMA),
                })
    write_csv("shot_noise_sensitivity_grid.csv", rows)


def information_bounds(trials=400000):
    fwhm, contrast, counts = 3.0e5, 0.03, 1.0e9
    analytic = frequency_std_hz(fwhm, contrast, counts)
    two_point = 1.0 / np.sqrt(two_point_fisher_information(fwhm, contrast, counts))
    grid = np.linspace(-fwhm, fwhm, 21)
    uniform = 1.0 / np.sqrt(fisher_information_center(grid, np.full(grid.size, counts / grid.size), fwhm, contrast))
    estimates = simulate_two_point_estimates(fwhm, contrast, counts, trials=trials, seed=SEED)
    return {
        "analytic_std_hz": float(analytic),
        "two_point_fisher_std_hz": float(two_point),
        "uniform_sweep_fisher_std_hz": float(uniform),
        "monte_carlo_std_hz": float(np.std(estimates, ddof=1)),
        "monte_carlo_trials": trials,
        "uniform_over_optimal": float(uniform / analytic),
    }


def allan_check():
    sample_interval = 0.01
    amplitude = 1.0e-12
    generator = np.random.default_rng(SEED + 1)
    samples = generator.normal(0.0, amplitude / np.sqrt(2.0 * sample_interval), size=2**20)
    clusters = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    taus, overlapping = overlapping_allan_deviation(samples, sample_interval, clusters)
    _, nonoverlapping = nonoverlapping_allan_deviation(samples, sample_interval, clusters)
    reference = white_noise_allan_reference(amplitude, taus)
    rows = []
    for tau, ref, over, non in zip(taus, reference, overlapping, nonoverlapping):
        rows.append({
            "tau_s": float(tau),
            "reference_t": float(ref),
            "overlapping_t": float(over),
            "nonoverlapping_t": float(non),
            "overlapping_over_reference": float(over / ref),
        })
    write_csv("allan_white_noise_check.csv", rows)
    return float(max(abs(row["overlapping_over_reference"] - 1.0) for row in rows))


def repeatability_power():
    rows = []
    for size in (10, 20, 30, 40, 50):
        for ratio in (2.0, 4.0):
            rows.append({
                "n_per_arm": size,
                "variance_ratio": ratio,
                "analytic_power": variance_ratio_power(size, ratio),
                "simulated_power": simulated_variance_ratio_power(size, ratio, trials=100000, seed=SEED),
            })
    write_csv("repeatability_power.csv", rows)
    return {
        "min_n_per_arm_ratio_2": minimum_sample_size(2.0),
        "min_n_per_arm_ratio_4": minimum_sample_size(4.0),
        "power_n10_ratio_2": variance_ratio_power(10, 2.0),
    }


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = {}
    summary["nv_axial_max_error_hz"] = axial_check()
    summary["nv_transverse_bias"] = transverse_check()
    summary["tetrahedral_linear_estimator_50ut"] = tetrahedral_study()
    shot_noise_grid()
    summary["information_bounds"] = information_bounds()
    summary["allan_max_relative_deviation"] = allan_check()
    summary["repeatability_power"] = repeatability_power()
    summary["environment"] = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    (RESULTS / "nv_and_noise_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
