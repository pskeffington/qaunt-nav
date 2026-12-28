import csv
import json
import math
import platform
from pathlib import Path

import numpy as np

from quantum_sensing import constants
from quantum_sensing.navigation import (
    anomaly_world,
    boustrophedon_waypoints,
    burn_in_rms,
    GridField,
    estimator_vector,
    polyline_track,
    position_uncertainty_axes,
    representation_error_rms,
    simulate_and_estimate,
    window_information_matrix,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "simulations" / "configs" / "navigation.json").read_text(encoding="utf-8"))
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"


def write_rows(name, rows):
    path = RESULTS / name
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_world(map_name, seed):
    spec = CONFIG["maps"][map_name]
    size = tuple(CONFIG["map"]["size_cells"])
    pixel = CONFIG["map"]["pixel_m"]
    inclination = math.radians(CONFIG["map"]["inclination_deg"])
    world = anomaly_world(size, pixel, spec["correlation_length_m"], spec["standard_deviation_t"], inclination, seed)
    vector_estimator = estimator_vector(world["vector"], pixel, CONFIG["map"]["smoothing_m"], CONFIG["map"]["survey_error_t"], seed + 60)
    direction = world["field_direction"]
    projected = sum(direction[index] * vector_estimator.components[index].values for index in range(3))
    estimator = {"scalar": GridField(projected, pixel), "vector": vector_estimator}
    return world, estimator


def build_world_with_map_error(map_name, seed, survey_error_t):
    spec = CONFIG["maps"][map_name]
    size = tuple(CONFIG["map"]["size_cells"])
    pixel = CONFIG["map"]["pixel_m"]
    inclination = math.radians(CONFIG["map"]["inclination_deg"])
    world = anomaly_world(size, pixel, spec["correlation_length_m"], spec["standard_deviation_t"], inclination, seed)
    vector_estimator = estimator_vector(world["vector"], pixel, CONFIG["map"]["smoothing_m"], survey_error_t, seed + 60)
    direction = world["field_direction"]
    projected = sum(direction[index] * vector_estimator.components[index].values for index in range(3))
    return world, {"scalar": GridField(projected, pixel), "vector": vector_estimator}


def make_setting(base, architecture):
    setting = dict(architecture)
    setting["ins_sd_m_per_sqrt_s"] = CONFIG["ins"]["random_walk_m_per_sqrt_s"]
    setting["platform_sd_t"] = CONFIG["environment"]["platform_sd_t"]
    setting["platform_tau_s"] = CONFIG["environment"]["platform_tau_s"]
    setting["diurnal_sd_t"] = CONFIG["environment"]["diurnal_sd_t"]
    return setting


def track_for(legs):
    track = CONFIG["track"]
    waypoints = boustrophedon_waypoints(track["origin_m"], track["leg_length_m"], track["spacing_m"], legs)
    return polyline_track(waypoints, track["speed_mps"], track["step_s"])


def run_architectures(map_name, world, estimator, trials):
    times, positions = track_for(CONFIG["track"]["legs"])
    rows = []
    for name, architecture in CONFIG["architectures"].items():
        setting = make_setting(None, architecture)
        pf_rms, final, ins_rms = [], [], []
        for trial in range(trials):
            seed = CONFIG["seed"] + 1000 * trial + 17
            result = simulate_and_estimate(setting, world, estimator, times, positions, CONFIG["map"]["field_t"], math.radians(CONFIG["map"]["inclination_deg"]), seed, CONFIG["filter"]["particles"], CONFIG["filter"]["prior_sd_m"])
            pf_rms.append(burn_in_rms(result["pf_error_m"], CONFIG["filter"]["burn_in_steps"]))
            final.append(float(result["pf_error_m"][-1]))
            ins_rms.append(burn_in_rms(result["ins_error_m"], CONFIG["filter"]["burn_in_steps"]))
        rows.append({
            "map": map_name,
            "architecture": name,
            "trials": trials,
            "pf_rms_m_mean": float(np.mean(pf_rms)),
            "pf_rms_m_sd": float(np.std(pf_rms, ddof=1)),
            "pf_final_m_mean": float(np.mean(final)),
            "ins_only_rms_m_mean": float(np.mean(ins_rms)),
            "representation_nt": result["representation_t"] * 1e9,
            "model_sd_nt": result["model_sd_t"] * 1e9,
        })
    return rows


def run_gnss_integration(map_name, world, estimator, trials):
    times, positions = track_for(CONFIG["track"]["legs"])
    base = CONFIG["architectures"]["rb87_scalar"]
    rows = []
    for label, gnss in (("magnetic_only", None), ("magnetic_plus_gnss_first_60s", CONFIG["gnss_integration"])):
        setting = make_setting(None, base)
        values = []
        for trial in range(trials):
            seed = CONFIG["seed"] + 1000 * trial + 911
            result = simulate_and_estimate(setting, world, estimator, times, positions, CONFIG["map"]["field_t"], math.radians(CONFIG["map"]["inclination_deg"]), seed, CONFIG["filter"]["particles"], CONFIG["filter"]["prior_sd_m"], gnss)
            values.append(burn_in_rms(result["pf_error_m"], CONFIG["filter"]["burn_in_steps"]))
        rows.append({"map": map_name, "configuration": label, "trials": trials, "pf_rms_m_mean": float(np.mean(values)), "pf_rms_m_sd": float(np.std(values, ddof=1))})
    return rows


def run_saturation(map_name, world, estimator):
    sweep = CONFIG["saturation_sweep"]
    times, positions = track_for(CONFIG["track"]["legs"])
    rows = []
    for noise in sweep["noise_1s_t"]:
        for bias in sweep["bias_sd_t"]:
            setting = make_setting(None, {"mode": "scalar", "noise_1s_t": noise, "bias_sd_t": bias, "dropout": 0.0, "attitude_sd_rad": 0.0})
            values = []
            for trial in range(sweep["trials"]):
                seed = CONFIG["seed"] + 1000 * trial + 333
                result = simulate_and_estimate(setting, world, estimator, times, positions, CONFIG["map"]["field_t"], math.radians(CONFIG["map"]["inclination_deg"]), seed, CONFIG["filter"]["particles"], CONFIG["filter"]["prior_sd_m"])
                values.append(burn_in_rms(result["pf_error_m"], CONFIG["filter"]["burn_in_steps"]))
            rows.append({"map": map_name, "noise_pt_per_rthz": noise * 1e12, "bias_sd_nt": bias * 1e9, "trials": sweep["trials"], "pf_rms_m_mean": float(np.mean(values)), "pf_rms_m_sd": float(np.std(values, ddof=1))})
    return rows


def observability(map_name, world, estimator):
    b_hat = world["field_direction"]
    field_t = CONFIG["map"]["field_t"]
    rows = []
    for legs_label, legs in (("boustrophedon", CONFIG["track"]["legs"]), ("straight", CONFIG["track"]["straight_legs"])):
        times, positions = track_for(legs)
        window = int(30.0 / CONFIG["track"]["step_s"])
        scalar_gradients = estimator["scalar"].gradient(positions)
        vector_gradients = estimator["vector"].gradient(positions)
        representation = representation_error_rms(world["scalar"], estimator["scalar"], positions)
        for name, architecture in CONFIG["architectures"].items():
            mode = architecture["mode"]
            systematic = architecture["bias_sd_t"] ** 2 + CONFIG["environment"]["platform_sd_t"] ** 2 + CONFIG["environment"]["diurnal_sd_t"] ** 2 + representation**2
            major_list, minor_list, cond_list, rank_list = [], [], [], []
            for start in range(0, len(times) - window, window):
                segment = slice(start, start + window)
                if mode == "scalar":
                    gradients = scalar_gradients[segment][:, None, :]
                    inverse = np.array([[1.0 / (architecture["noise_1s_t"] ** 2 + systematic)]])
                else:
                    gradients = vector_gradients[segment]
                    projector = np.eye(3) - np.outer(b_hat, b_hat)
                    covariance = (architecture["noise_1s_t"] ** 2 + systematic) * np.eye(3)
                    covariance += (architecture["attitude_sd_rad"] * field_t) ** 2 * projector
                    inverse = np.linalg.inv(covariance)
                information = window_information_matrix(gradients, inverse)
                eigenvalues = np.linalg.eigvalsh(information)
                rank = int(np.sum(eigenvalues > 1e-12 * max(eigenvalues.max(), 1e-300)))
                rank_list.append(rank)
                cond_list.append(float(eigenvalues.max() / max(eigenvalues.min(), 1e-300)))
                if rank == 2:
                    axes, _ = position_uncertainty_axes(information)
                    major_list.append(float(axes[1]))
                    minor_list.append(float(axes[0]))
            rows.append({
                "map": map_name,
                "track": legs_label,
                "architecture": name,
                "windows": len(rank_list),
                "fraction_rank2": float(np.mean(np.array(rank_list) == 2)),
                "median_condition_number": float(np.median(cond_list)),
                "median_major_sd_m": float(np.median(major_list)) if major_list else float("nan"),
                "median_minor_sd_m": float(np.median(minor_list)) if minor_list else float("nan"),
                "systematic_sd_nt": math.sqrt(systematic) * 1e9,
            })
    return rows


def run_base_corrected_scenario(trials):
    rows = []
    survey_error = 1.0e-10
    world, estimator = build_world_with_map_error("local_gradient", CONFIG["seed"] + 77, survey_error)
    times, positions = track_for(CONFIG["track"]["legs"])
    for name in ("rb87_scalar", "nv_scalar", "fluxgate_total_field", "fluxgate_vector_att1e-5"):
        architecture = dict(CONFIG["architectures"][name])
        architecture["bias_sd_t"] = architecture["bias_sd_t"] * 0.1
        setting = make_setting(None, architecture)
        setting["platform_sd_t"] = 2.0e-10
        setting["diurnal_sd_t"] = 5.0e-11
        pf_values, ins_values = [], []
        for trial in range(trials):
            seed = CONFIG["seed"] + 1000 * trial + 777
            result = simulate_and_estimate(setting, world, estimator, times, positions, CONFIG["map"]["field_t"], math.radians(CONFIG["map"]["inclination_deg"]), seed, CONFIG["filter"]["particles"], CONFIG["filter"]["prior_sd_m"])
            pf_values.append(burn_in_rms(result["pf_error_m"], CONFIG["filter"]["burn_in_steps"]))
            ins_values.append(burn_in_rms(result["ins_error_m"], CONFIG["filter"]["burn_in_steps"]))
        rows.append({"scenario": "base_corrected_calibrated", "architecture": name, "trials": trials, "map_survey_error_nt": 0.1, "bias_sd_nt": setting["bias_sd_t"] * 1e9, "diurnal_sd_nt": 0.05, "platform_sd_nt": 0.2, "pf_rms_m_mean": float(np.mean(pf_values)), "pf_rms_m_sd": float(np.std(pf_values, ddof=1)), "ins_only_rms_m_mean": float(np.mean(ins_values))})
    write_rows("navigation_scenario_base_corrected.csv", rows)


def main():
    import sys

    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    trials = CONFIG["trials"]
    if part in ("architectures", "all"):
        rows, obs = [], []
        for index, map_name in enumerate(CONFIG["maps"]):
            world, estimator = build_world(map_name, CONFIG["seed"] + 10 * index)
            rows += run_architectures(map_name, world, estimator, trials)
            obs += observability(map_name, world, estimator)
        write_rows("navigation_architectures.csv", rows)
        write_rows("navigation_observability_windows.csv", obs)
    if part in ("sweeps", "all"):
        world, estimator = build_world("local_gradient", CONFIG["seed"])
        write_rows("navigation_gnss_integration.csv", run_gnss_integration("local_gradient", world, estimator, trials))
        write_rows("navigation_saturation.csv", run_saturation("local_gradient", world, estimator))
    if part in ("scenario", "all"):
        run_base_corrected_scenario(trials)
    if part in ("maperror", "all"):
        rows = []
        times, positions = track_for(CONFIG["track"]["legs"])
        for map_name in CONFIG["maps"]:
            for survey_error in (1.0e-10, 3.0e-10, 1.0e-9):
                world, estimator = build_world_with_map_error(map_name, CONFIG["seed"] + 77, survey_error)
                setting = make_setting(None, CONFIG["architectures"]["rb87_scalar"])
                pf_values, ins_values = [], []
                for trial in range(CONFIG["saturation_sweep"]["trials"]):
                    seed = CONFIG["seed"] + 1000 * trial + 555
                    result = simulate_and_estimate(setting, world, estimator, times, positions, CONFIG["map"]["field_t"], math.radians(CONFIG["map"]["inclination_deg"]), seed, CONFIG["filter"]["particles"], CONFIG["filter"]["prior_sd_m"])
                    pf_values.append(burn_in_rms(result["pf_error_m"], CONFIG["filter"]["burn_in_steps"]))
                    ins_values.append(burn_in_rms(result["ins_error_m"], CONFIG["filter"]["burn_in_steps"]))
                gradient_scale = float(np.std(np.gradient(world["scalar"].values, CONFIG["map"]["pixel_m"], axis=1)))
                rows.append({"map": map_name, "map_survey_error_nt": survey_error * 1e9, "gradient_rms_nt_per_m": gradient_scale * 1e9, "trials": CONFIG["saturation_sweep"]["trials"], "pf_rms_m_mean": float(np.mean(pf_values)), "pf_rms_m_sd": float(np.std(pf_values, ddof=1)), "ins_only_rms_m_mean": float(np.mean(ins_values))})
        write_rows("navigation_map_error_sweep.csv", rows)
    summary = {"numpy": np.__version__, "python": platform.python_version(), "trials": trials, "seed": CONFIG["seed"], "grid_spacing_m": 2.0, "part": part, "estimator_consistency": "scalar estimator is the projection of the vector estimator"}
    (RESULTS / "navigation_summary_{}.json".format(part)).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
