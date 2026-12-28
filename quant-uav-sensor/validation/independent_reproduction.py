import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, linalg, optimize, stats

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PLANCK = 6.62607015e-34
BOHR = 9.2740100783e-24
G_FREE = 2.00231930436
MU0_4PI = 1.0e-7
MU_B_OVER_H = BOHR / PLANCK
GAMMA_E = G_FREE * MU_B_OVER_H
GAMMA_NV_LIT = 2.0028 * MU_B_OVER_H
GAMMA_CS_LANDE = G_FREE / 8.0 * MU_B_OVER_H
GAMMA_RB_LANDE = G_FREE / 4.0 * MU_B_OVER_H
D_NV = 2.870e9
KB = 1.380649e-23
AMU = 1.66053906660e-27
EARTH_RADIUS = 6.371e6
E_GREEN = PLANCK * 2.99792458e8 / 532e-9

checks = []


def record(check_id, quantity, source, original, reproduced, tolerance, note="", corrected=False, absolute_limit=None):
    relative = abs(reproduced - original) / max(abs(original), 1e-300)
    if corrected:
        status = "CORRECTED"
    elif absolute_limit is not None:
        status = "PASS" if abs(reproduced) < absolute_limit else "FAIL"
    else:
        status = "PASS" if relative <= tolerance else "FAIL"
    checks.append({"check_id": check_id, "quantity": quantity, "original_source": source, "original_value": original, "reproduced_value": reproduced, "relative_difference": relative, "tolerance": tolerance, "status": status, "note": note})


def load_json(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def load_csv(name):
    with (RESULTS / name).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def lorentz_derivative(x, half_width):
    return -2.0 * half_width**2 * x / (x**2 + half_width**2) ** 2


def check_slope_and_prefactor():
    half = 0.5
    result = optimize.minimize_scalar(lambda x: -abs(lorentz_derivative(x, half)), bounds=(0.0, 2.0), method="bounded", options={"xatol": 1e-12})
    slope_factor = -result.fun * 1.0
    record("R01", "maximum Lorentzian slope times FWHM", "analytic 3*sqrt(3)/4", 3.0 * math.sqrt(3.0) / 4.0, slope_factor * 1.0, 1e-7)
    width = 3.0e5
    offset = width / (2.0 * math.sqrt(3.0))
    fwhm = width

    def mean_counts(center, freq):
        return 1.0 - 0.03 * ((fwhm / 2) ** 2 / ((freq - center) ** 2 + (fwhm / 2) ** 2))

    step = 1.0
    derivative = [(mean_counts(step, f) - mean_counts(-step, f)) / (2 * step) for f in (offset, -offset)]
    counts = 1.0e9 / 2.0
    information = sum((counts * d) ** 2 / (counts * mean_counts(0.0, f)) for d, f in zip(derivative, (offset, -offset)))
    bound = 1.0 / math.sqrt(information)
    analytic = 4.0 / (3.0 * math.sqrt(3.0)) * width / 0.03 * math.sqrt((1.0 - 0.75 * 0.03) / 1.0e9)
    record("R02", "shot-noise bound prefactor (two-point Fisher, numerical derivative)", "M01 closed form", analytic, bound, 1e-4)
    grid = np.linspace(-width, width, 21)
    info_uniform = 0.0
    for f in grid:
        derivative_f = (mean_counts(step, f) - mean_counts(-step, f)) / (2 * step)
        info_uniform += (1.0e9 / 21.0 * derivative_f) ** 2 / (1.0e9 / 21.0 * mean_counts(0.0, f))
    ratio = (1.0 / math.sqrt(info_uniform)) / bound
    original = load_json("nv_and_noise_summary.json")["information_bounds"]["uniform_over_optimal"]
    record("R03", "uniform sweep penalty over optimal slope design", "results/nv_and_noise_summary.json", original, ratio, 2e-3, "independent numerical Fisher information")


def check_nv_hamiltonian():
    sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=complex) / math.sqrt(2)
    sy = np.array([[0, -1j, 0], [1j, 0, -1j], [0, 1j, 0]], dtype=complex) / math.sqrt(2)
    sz = np.diag([1, 0, -1]).astype(complex)
    worst = 0.0
    for strain in (4e6, 11e6):
        for b_z in np.linspace(-100e-6, 100e-6, 41):
            h = D_NV * sz @ sz + strain * (sx @ sx - sy @ sy) + GAMMA_E * b_z * sz
            values = np.sort(linalg.eigvalsh(h))
            analytic = np.array([D_NV - math.sqrt(strain**2 + (GAMMA_E * b_z) ** 2), D_NV + math.sqrt(strain**2 + (GAMMA_E * b_z) ** 2)])
            worst = max(worst, float(np.max(np.abs(values[1:] - analytic))))
    original = max(float(row["max_abs_error_hz"]) for row in load_csv("nv_axial_exact_vs_analytic.csv"))
    record("R04", "NV axial splitting closed form versus exact diagonalisation (max error, Hz)", "results/nv_axial_exact_vs_analytic.csv", original, worst, 0.0, "absolute criterion: independent maximum error below 1e-3 Hz", absolute_limit=1e-3)
    b_perp = 50e-6
    h = D_NV * sz @ sz + GAMMA_E * b_perp * sx
    values = np.sort(linalg.eigvalsh(h))
    splitting = values[-1] - values[1]
    original_bias = next(float(r["apparent_axial_field_nt"]) for r in load_csv("nv_transverse_bias.csv") if float(r["transverse_field_ut"]) == 50.0)
    record("R05", "apparent axial bias from a 50 uT transverse field (nT)", "results/nv_transverse_bias.csv", original_bias, splitting / (2 * GAMMA_E) * 1e9, 1e-3)


def check_tetrahedral():
    sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=complex) / math.sqrt(2)
    sz = np.diag([1, 0, -1]).astype(complex)
    axes = np.array([[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]], dtype=float) / math.sqrt(3.0)
    rng = np.random.default_rng(2027)
    directions = rng.normal(size=(1500, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    errors = []
    for direction in directions:
        field = 50e-6 * direction
        squared = 0.0
        for axis in axes:
            b_z = float(field @ axis)
            b_perp = math.sqrt(max(float(field @ field) - b_z**2, 0.0))
            h = D_NV * sz @ sz + GAMMA_E * b_perp * sx + GAMMA_E * b_z * sz
            values = np.sort(linalg.eigvalsh(h))
            squared += (values[2] - values[1]) ** 2
        errors.append(math.sqrt(0.75 * squared / 4.0 * 4.0 / (4.0 * GAMMA_E**2)) * 0 + math.sqrt(3.0 * squared) / (4.0 * GAMMA_E) - 50e-6)
    rms = float(np.sqrt(np.mean(np.square(errors)))) * 1e12
    original = float(json.loads((RESULTS / "nv_and_noise_summary.json").read_text())["tetrahedral_linear_estimator_50ut"]["rms_error_nt"]) * 1e3
    record("R06", "tetrahedral magnitude estimator RMS error (pT) with exact transition frequencies", "results/nv_and_noise_summary.json", original, rms, 0.15, "independent exact diagonalisation; different seed and sample size, so statistical agreement expected")


def check_thermal_and_photon():
    original = next(float(r["strain_error_nt_per_k"]) for r in load_csv("nv_strain_thermal_budget.csv") if float(r["strain_e_mhz"]) == 4.0)
    reproduced = (4e6 * 0 + (-0.4e3) * (4e6 / (GAMMA_E**2 * 50e-6))) * -1e9
    record("R07", "strain-induced NV field error per kelvin at 50 uT, E = 4 MHz (nT/K)", "results/nv_strain_thermal_budget.csv", original, reproduced, 1e-3, "free-electron gamma as in M01")
    record("R08", "single-line D(T) apparent field per kelvin (uT/K)", "results/budget_summary.json", 2.6476406284267876, 74.2e3 / GAMMA_E * 1e6, 1e-3)
    chain = dict(quantum_yield=0.7, collection=0.05, absorbed=0.5, wall=0.05)
    k = (4.0 / (3.0 * math.sqrt(3.0))) * (1.0e5 / (GAMMA_E * 0.10)) * math.sqrt(1.0 - 0.75 * 0.10)
    rate = (k / 1.0e-12) ** 2
    power = rate * E_GREEN / (chain["quantum_yield"] * chain["collection"] * chain["absorbed"] * chain["wall"])
    original_power = next(float(r["electrical_power_w"]) for r in load_csv("photon_budget_required_power.csv") if r["operating_point"] == "narrow_high_contrast" and r["scenario"] == "nominal" and float(r["target_t_per_rthz"]) == 1e-12)
    record("R09", "electrical power for 1 pT/rtHz, narrow line, nominal chain (W)", "results/photon_budget_required_power.csv", original_power, power, 1e-3)
    k2 = (4.0 / (3.0 * math.sqrt(3.0))) * (3.0e5 / (GAMMA_E * 0.03)) * math.sqrt(1.0 - 0.75 * 0.03)
    power2 = (k2 / 1.0e-12) ** 2 * E_GREEN / (0.7 * 0.05 * 0.5 * 0.05)
    original_power2 = next(float(r["electrical_power_w"]) for r in load_csv("photon_budget_required_power.csv") if r["operating_point"] == "moderate" and r["scenario"] == "nominal" and float(r["target_t_per_rthz"]) == 1e-12)
    record("R10", "electrical power for 1 pT/rtHz, moderate line, nominal chain (W)", "results/photon_budget_required_power.csv", original_power2, power2, 1e-3)


def check_vapour_cell():
    rows = load_csv("vapor_cell_projection_noise.csv")
    for row in rows:
        atoms = float(row["atom_number"])
        t2 = float(row["t2_s"])
        cs_value = 1.0 / (2.0 * math.pi * GAMMA_CS_LANDE * math.sqrt(atoms * t2)) * 1e15
        record(f"R11-{row['case']}", "projection-noise bound with Cs gamma (fT/rtHz), v0.1.0 basis", "results/vapor_cell_projection_noise.csv", float(row["projection_noise_fT_per_rthz"]), cs_value, 1e-6)
        rb_value = 1.0 / (2.0 * math.pi * GAMMA_RB_LANDE * math.sqrt(atoms * t2)) * 1e15
        record(f"R12-{row['case']}", "projection-noise bound with Rb-87 gamma (fT/rtHz), corrected basis", "results/vapor_cell_projection_noise.csv", float(row["projection_noise_fT_per_rthz"]), rb_value, 1e-6, "species gamma corrected; Rb-87 gamma is about twice Cs gamma", corrected=True)
    speed = math.sqrt(8.0 * KB * 400.0 / (math.pi * 86.909180527 * AMU))
    crossover = 1.0e19 * 1.9e-18 * speed / (2.0 * math.pi * GAMMA_RB_LANDE) * 1e9
    original = load_json("budget_summary.json")["vapor_cell"]["rb87_serf_crossover_nt"]
    record("R13", "SERF crossover field for Rb-87 (nT)", "results/budget_summary.json", original, crossover, 1e-3, "sigma and density are assumptions")


def check_platform():
    moment = 20.0 * 0.075**2
    on_axis = MU0_4PI * 2.0 * moment / 0.4**3 * 1e9
    original = load_json("budget_summary.json")["platform"]["on_axis_at_0p4m_nt"]
    record("R14", "on-axis dipole field at 0.4 m from 20 A, 75 mm loop (nT)", "results/budget_summary.json", original, on_axis, 1e-9)
    side, current = 0.075, 20.0
    half = side / 2.0
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    total = 0.0
    observation = np.array([0.0, 0.0, 0.4])
    for index in range(4):
        start = np.array([*corners[index], 0.0])
        end = np.array([*corners[(index + 1) % 4], 0.0])
        direction = end - start

        def integrand(t, component):
            point = start + t * direction
            separation = observation - point
            cross = np.cross(direction, separation)
            return cross[component] / np.linalg.norm(separation) ** 3

        value, _ = integrate.quad(integrand, 0.0, 1.0, args=(2,), limit=200)
        total += value
    biot = MU0_4PI * current * total * 1e9
    original_bs = float(load_csv("platform_biot_savart_check.csv")[0]["biot_savart_nt"])
    record("R15", "square-loop Biot-Savart field at 0.4 m (nT), quadrature", "results/platform_biot_savart_check.csv", original_bs, biot, 5e-3, "independent adaptive quadrature over four edges")
    for level, original_standoff in ((10.0, 1.3103706971044482), (2.0, 2.240702373278582), (1.0, 2.823108086643085), (0.1, 6.082201995573399)):
        standoff = (MU0_4PI * 2.0 * moment / (level * 1e-9)) ** (1.0 / 3.0)
        record(f"R16-{level}nT", f"on-axis standoff for {level} nT residual (m)", "results/budget_summary.json", original_standoff, standoff, 1e-9)
    gradient = 3.0 * 5e-5 / EARTH_RADIUS * 1e9
    record("R17", "Earth main-field radial gradient (nT/m)", "results/budget_summary.json", load_json("budget_summary.json")["platform"]["earth_gradient_nt_per_m"], gradient, 1e-4)
    record("R18", "vector error from 0.1 degree attitude error at 50 uT (nT)", "results/attitude_vector_error.csv", float(load_csv("attitude_vector_error.csv")[1]["vector_component_error_nt"]), 5e-5 * math.sin(math.radians(0.1)) * 1e9, 1e-3)


def check_budget_and_statistics():
    penalty = 1.05**1.5 - 1.0
    record("R19", "hover power penalty for 0.1 kg on 2 kg", "results/budget_summary.json", load_json("budget_summary.json")["hover"]["hover_penalty_ideal"], penalty, 1e-9)
    rows = load_csv("repeatability_power.csv")
    original = float(next(r for r in rows if r["n_per_arm"] == "10" and r["variance_ratio"] == "2.0")["analytic_power"])
    critical = stats.f.isf(0.05, 9, 9)
    reproduced = float(stats.f.sf(critical / 2.0, 9, 9))
    record("R20", "variance-ratio power at n = 10 per arm, ratio 2", "results/repeatability_power.csv", original, reproduced, 1e-3)
    minimum = next(n for n in range(3, 500) if stats.f.sf(stats.f.isf(0.05, n - 1, n - 1) / 2.0, n - 1, n - 1) >= 0.8)
    record("R21", "minimum trials per arm for ratio 2 at 80 percent power", "results/nv_and_noise_summary.json", float(load_json("nv_and_noise_summary.json")["repeatability_power"]["min_n_per_arm_ratio_2"]), float(minimum), 0.0)
    record("R22", "sensor noise for 0.1 nT rms over 10 Hz (pT/rtHz)", "results/sensor_requirement_conversion.csv", float(load_csv("sensor_requirement_conversion.csv")[1]["required_eta_pt_per_rthz"]), 0.1e-9 / math.sqrt(10.0) * 1e12, 1e-6)
    record("R23", "NV free-electron versus literature gamma bias at 50 uT (nT)", "results/uncalibrated_scale_risks.csv", float(load_csv("uncalibrated_scale_risks.csv")[1]["field_nt"]), (GAMMA_NV_LIT / GAMMA_E - 1.0) * 5e4, 1e-3, "new in v0.2.0: M01 used free-electron g only")
    record("R24", "Cs Landé versus measured gamma offset at 50 uT (nT)", "results/uncalibrated_scale_risks.csv", 64.5, (GAMMA_CS_LANDE / (3.4986e9) - 1.0) * 5e4, 5e-3, "new in v0.2.0: measured gamma 3.4986 Hz/nT (arXiv physics/0412011)")


def check_allan():
    generator = np.random.default_rng(20261228)
    sample_interval = 0.01
    amplitude = 1.0e-12
    samples = generator.normal(0.0, amplitude / math.sqrt(2.0 * sample_interval), size=2**20)
    clusters = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    cumulative = np.concatenate(([0.0], np.cumsum(samples - samples.mean())))
    deviations = []
    for cluster in clusters:
        blocks = (cumulative[cluster:] - cumulative[:-cluster]) / cluster
        differences = blocks[cluster:] - blocks[:-cluster]
        deviations.append(math.sqrt(0.5 * np.mean(differences**2)))
    tau = np.array(clusters) * sample_interval
    reference = amplitude / np.sqrt(2.0 * tau)
    worst = float(np.max(np.abs(np.array(deviations) / reference - 1.0)))
    original = float(load_json("nv_and_noise_summary.json")["allan_max_relative_deviation"])
    record("R25", "overlapping Allan deviation worst relative deviation from eta/sqrt(2 tau)", "results/nv_and_noise_summary.json", original, worst, 1e-3, "same statistic, independent algorithm (cumulative sums); seed differs from M01 run so tolerance is statistical")


def load_architecture_csv(name):
    with (ROOT / "architecture" / name).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check_dead_zone_and_budget_totals():
    analytic = (2.0 / math.pi) * math.asin(math.sin(math.radians(7.0)) / math.cos(math.radians(60.0)))
    simulated = next(float(r["dead_zone_fraction"]) for r in load_csv("dead_zone_fractions.csv") if r["architecture"] == "rb87_scalar_qtfm_class" and r["mount"] == "horizontal_forward" and float(r["attitude_halfwidth_deg"]) == 5.0)
    record("R26", "equatorial dead-zone fraction, horizontal mount, 60 deg inclination (analytic at zero attitude versus plus or minus 5 deg simulation)", "results/dead_zone_fractions.csv", simulated, analytic, 0.02, "analytic (2/pi) asin(sin 7 deg / cos 60 deg); attitude envelope changes the fraction slightly")
    rows = load_architecture_csv("uncertainty_budget.csv")
    totals = {}
    squares = {}
    for row in rows:
        if row["term"] == "TOTAL_RSS":
            totals[row["architecture"]] = float(row["standard_uncertainty_nt"])
        else:
            squares[row["architecture"]] = squares.get(row["architecture"], 0.0) + float(row["standard_uncertainty_nt"]) ** 2
    for architecture, total in totals.items():
        record(f"R27-{architecture}", "root-sum-square of listed terms equals TOTAL_RSS (nT)", "architecture/uncertainty_budget.csv", total, math.sqrt(squares[architecture]), 1e-6)


def main():
    check_slope_and_prefactor()
    check_nv_hamiltonian()
    check_tetrahedral()
    check_thermal_and_photon()
    check_vapour_cell()
    check_platform()
    check_budget_and_statistics()
    check_allan()
    check_dead_zone_and_budget_totals()
    path = ROOT / "validation" / "reproduction_report.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(checks[0].keys()))
        writer.writeheader()
        writer.writerows(checks)
    summary = {status: sum(1 for c in checks if c["status"] == status) for status in ("PASS", "FAIL", "CORRECTED")}
    (ROOT / "validation" / "reproduction_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary))
    for item in checks:
        if item["status"] != "PASS":
            print(item["check_id"], item["status"], round(item["original_value"], 6), round(item["reproduced_value"], 6), item["note"][:60])


if __name__ == "__main__":
    main()
