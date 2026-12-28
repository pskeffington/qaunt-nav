import math

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates


class GridField:
    def __init__(self, values, pixel_m):
        self.values = np.asarray(values, dtype=float)
        self.pixel_m = float(pixel_m)

    def sample(self, points_m):
        points = np.asarray(points_m, dtype=float)
        columns = points[..., 0] / self.pixel_m
        rows = points[..., 1] / self.pixel_m
        return map_coordinates(self.values, [rows, columns], order=1, mode="nearest")

    def gradient(self, points_m, step_m=0.5):
        offset_x = np.array([step_m, 0.0])
        offset_y = np.array([0.0, step_m])
        gradient_x = (self.sample(points_m + offset_x) - self.sample(points_m - offset_x)) / (2.0 * step_m)
        gradient_y = (self.sample(points_m + offset_y) - self.sample(points_m - offset_y)) / (2.0 * step_m)
        return np.stack([gradient_x, gradient_y], axis=-1)


class VectorGridField:
    def __init__(self, components):
        self.components = list(components)

    def sample(self, points_m):
        return np.stack([component.sample(points_m) for component in self.components], axis=-1)

    def gradient(self, points_m):
        return np.stack([component.gradient(points_m) for component in self.components], axis=1)


def gaussian_random_field(size, pixel_m, correlation_length_m, standard_deviation, seed):
    generator = np.random.default_rng(seed)
    rows, columns = size
    ky = 2.0 * np.pi * np.fft.fftfreq(rows, d=pixel_m)
    kx = 2.0 * np.pi * np.fft.fftfreq(columns, d=pixel_m)
    spectrum = np.exp(-0.25 * (ky[:, None] ** 2 + kx[None, :] ** 2) * correlation_length_m**2)
    field = np.real(np.fft.ifft2(np.fft.fft2(generator.standard_normal(size)) * spectrum))
    return standard_deviation * (field - field.mean()) / field.std()


def anomaly_world(size, pixel_m, correlation_length_m, standard_deviation, inclination_rad, seed):
    components = np.stack(
        [gaussian_random_field(size, pixel_m, correlation_length_m, standard_deviation, seed + index) for index in range(3)]
    )
    field_direction = np.array([math.cos(inclination_rad), 0.0, math.sin(inclination_rad)])
    scalar = np.tensordot(field_direction, components, axes=(0, 0))
    return {
        "vector": VectorGridField([GridField(components[index], pixel_m) for index in range(3)]),
        "scalar": GridField(scalar, pixel_m),
        "field_direction": field_direction,
    }


def estimator_grid(true_values, pixel_m, smoothing_m, survey_error_std, seed, survey_correlation_m=40.0):
    smoothed = gaussian_filter(true_values, sigma=smoothing_m / pixel_m, mode="nearest")
    survey_error = gaussian_random_field(true_values.shape, pixel_m, survey_correlation_m, survey_error_std, seed)
    return GridField(smoothed + survey_error, pixel_m)


def estimator_vector(true_components, pixel_m, smoothing_m, survey_error_std, seed):
    grids = []
    for index, component in enumerate(true_components.components):
        grids.append(estimator_grid(component.values, pixel_m, smoothing_m, survey_error_std, seed + 100 + index))
    return VectorGridField(grids)


def boustrophedon_waypoints(origin_m, leg_length_m, spacing_m, legs):
    x0, y0 = origin_m
    points = []
    for leg in range(legs):
        y = y0 + leg * spacing_m
        start, end = ((x0, y), (x0 + leg_length_m, y)) if leg % 2 == 0 else ((x0 + leg_length_m, y), (x0, y))
        points.append(start)
        points.append(end)
    return np.array(points, dtype=float)


def polyline_track(waypoints_m, speed_mps, step_s):
    waypoints = np.asarray(waypoints_m, dtype=float)
    segments = np.diff(waypoints, axis=0)
    lengths = np.linalg.norm(segments, axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))
    total_time = cumulative[-1] / speed_mps
    times = np.arange(0.0, total_time + 1e-9, step_s)
    distances = np.minimum(times * speed_mps, cumulative[-1])
    index = np.clip(np.searchsorted(cumulative, distances, side="right") - 1, 0, len(lengths) - 1)
    fraction = (distances - cumulative[index]) / lengths[index]
    positions = waypoints[index] + fraction[:, None] * segments[index]
    return times, positions


def ar1_series(count, step_s, time_constant_s, standard_deviation, generator):
    rho = math.exp(-step_s / time_constant_s)
    innovation = standard_deviation * math.sqrt(1.0 - rho * rho)
    series = np.zeros(count)
    series[0] = generator.normal(0.0, standard_deviation)
    for index in range(1, count):
        series[index] = rho * series[index - 1] + generator.normal(0.0, innovation)
    return series


def systematic_resample(positions, weights, generator):
    count = len(weights)
    cumulative = np.cumsum(weights)
    cumulative[-1] = 1.0
    pointers = generator.uniform(0.0, 1.0 / count) + np.arange(count) / count
    indices = np.searchsorted(cumulative, pointers)
    return positions[indices]


def particle_filter(measurements, valid, predict, inverse_covariance, increments, process_sd_m,
                    prior_mean_m, prior_sd_m, particle_count, seed, gnss_fixes=None, gnss_sd_m=None, jitter_m=0.2):
    generator = np.random.default_rng(seed)
    positions = np.asarray(prior_mean_m, dtype=float) + prior_sd_m * generator.standard_normal((particle_count, 2))
    weights = np.full(particle_count, 1.0 / particle_count)
    estimates = np.zeros((len(measurements), 2))
    for step in range(len(measurements)):
        positions = positions + increments[step] + process_sd_m * generator.standard_normal((particle_count, 2))
        log_weights = np.log(weights + 1e-300)
        if valid[step]:
            residual = measurements[step] - predict(positions)
            log_weights = log_weights - 0.5 * np.einsum("ni,ij,nj->n", residual, inverse_covariance, residual)
        if gnss_fixes is not None and step in gnss_fixes:
            offset = positions - gnss_fixes[step]
            log_weights = log_weights - 0.5 * np.sum(offset**2, axis=1) / gnss_sd_m**2
        log_weights = log_weights - log_weights.max()
        weights = np.exp(log_weights)
        weights = weights / weights.sum()
        estimates[step] = weights @ positions
        if 1.0 / np.sum(weights**2) < particle_count / 2.0:
            positions = systematic_resample(positions, weights, generator)
            positions = positions + jitter_m * generator.standard_normal(positions.shape)
            weights = np.full(particle_count, 1.0 / particle_count)
    return estimates


def representation_error_rms(world_scalar, estimator_scalar, points_m):
    difference = world_scalar.sample(points_m) - estimator_scalar.sample(points_m)
    return float(np.sqrt(np.mean(difference**2)))


def window_information_matrix(gradients, inverse_covariance):
    return np.einsum("wdi,de,wej->ij", gradients, inverse_covariance, gradients)


def position_uncertainty_axes(information):
    covariance = np.linalg.inv(information)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    return np.sqrt(np.maximum(eigenvalues, 0.0)), eigenvectors


def simulate_and_estimate(setting, world, estimator, track_times, track_positions, field_magnitude_t,
                          inclination_rad, seed, particle_count=1500, prior_sd_m=5.0, gnss=None):
    generator = np.random.default_rng(seed)
    count = len(track_times)
    step = float(track_times[1] - track_times[0])
    truth_increments = np.diff(track_positions, axis=0, prepend=track_positions[:1])
    ins_sd = setting["ins_sd_m_per_sqrt_s"] * math.sqrt(step)
    ins_error = generator.normal(0.0, ins_sd, (count, 2))
    ins_error[0] = 0.0
    increments = truth_increments + ins_error
    direction = world["field_direction"]
    bias_sd = setting["bias_sd_t"]
    noise_sd = setting["noise_1s_t"]
    platform_sd = setting["platform_sd_t"]
    tau = setting["platform_tau_s"]
    diurnal_sd = setting["diurnal_sd_t"]
    diurnal = generator.normal(0.0, diurnal_sd)
    valid = generator.random(count) >= setting["dropout"]
    if setting["mode"] == "scalar":
        anomaly = world["scalar"].sample(track_positions)
        bias = generator.normal(0.0, bias_sd)
        platform = ar1_series(count, step, tau, platform_sd, generator)
        measurements = (field_magnitude_t + anomaly + bias + platform + diurnal + generator.normal(0.0, noise_sd, count))[:, None]
        representation = representation_error_rms(world["scalar"], estimator["scalar"], track_positions)
        variance = noise_sd**2 + bias_sd**2 + platform_sd**2 + diurnal_sd**2 + representation**2
        inverse_covariance = np.array([[1.0 / variance]])

        def predict(points):
            return field_magnitude_t + estimator["scalar"].sample(points)[:, None]
    else:
        b_vec = field_magnitude_t * direction
        anomaly = world["vector"].sample(track_positions)
        attitude_error = np.cross(b_vec, generator.normal(0.0, setting["attitude_sd_rad"], 3))
        bias = generator.normal(0.0, bias_sd, 3)
        platform = np.stack([ar1_series(count, step, tau, platform_sd, generator) for _ in range(3)], axis=1)
        diurnal_vector = diurnal * direction
        measurements = b_vec + anomaly + attitude_error + bias + platform + diurnal_vector + generator.normal(0.0, noise_sd, (count, 3))
        differences = world["vector"].sample(track_positions) - estimator["vector"].sample(track_positions)
        representation = float(np.sqrt(np.mean(differences**2)))
        projector = np.eye(3) - np.outer(direction, direction)
        covariance = (noise_sd**2 + bias_sd**2 + platform_sd**2 + representation**2) * np.eye(3)
        covariance += diurnal_sd**2 * np.outer(direction, direction)
        covariance += (setting["attitude_sd_rad"] * field_magnitude_t) ** 2 * projector
        inverse_covariance = np.linalg.inv(covariance)

        def predict(points):
            return b_vec + estimator["vector"].sample(points)
    gnss_fixes = None
    gnss_sd = None
    if gnss is not None:
        gnss_fixes = {}
        for index in range(0, count, int(gnss["period_steps"])):
            if index * step <= gnss["until_s"]:
                gnss_fixes[index] = track_positions[index] + generator.normal(0.0, gnss["sd_m"], 2)
        gnss_sd = gnss["sd_m"]
    ins_estimate = track_positions[0] + np.cumsum(increments, axis=0)
    ins_positions = np.vstack([track_positions[:1], ins_estimate[:-1]])
    ins_positions = track_positions[0] + np.cumsum(np.vstack([np.zeros((1, 2)), increments[1:]]), axis=0)
    estimates = grid_bayes_filter(measurements, valid, predict, inverse_covariance, ins_positions, ins_sd,
                                  prior_sd_m, gnss_fixes=gnss_fixes, gnss_sd_m=gnss_sd)
    pf_error = np.linalg.norm(estimates - track_positions, axis=1)
    ins_error_m = np.linalg.norm(ins_estimate - track_positions, axis=1)
    return {"pf_error_m": pf_error, "ins_error_m": ins_error_m, "representation_t": representation, "model_sd_t": float(np.sqrt(1.0 / inverse_covariance[0, 0])) if setting["mode"] == "scalar" else float(np.sqrt(np.trace(covariance) / 3.0))}


def burn_in_rms(errors, burn_in_steps=30):
    return float(np.sqrt(np.mean(errors[burn_in_steps:] ** 2)))


def grid_bayes_filter(measurements, valid, predict, inverse_covariance, ins_positions, process_sd_m,
                      prior_sd_m, half_width_m=60.0, spacing_m=2.0, gnss_fixes=None, gnss_sd_m=None):
    axis = np.arange(-half_width_m, half_width_m + 0.5 * spacing_m, spacing_m)
    shape = (axis.size, axis.size)
    grid_x, grid_y = np.meshgrid(axis, axis)
    errors = np.stack([grid_x.ravel(), grid_y.ravel()], axis=1)
    posterior = np.exp(-0.5 * np.sum(errors**2, axis=1) / prior_sd_m**2)
    posterior = posterior / posterior.sum()
    blur_cells = process_sd_m / spacing_m
    estimates = np.zeros((len(measurements), 2))
    for step in range(len(measurements)):
        if step > 0 and blur_cells > 0.0:
            blurred = gaussian_filter(posterior.reshape(shape), sigma=blur_cells, mode="constant", cval=0.0)
            posterior = blurred.ravel()
            posterior = posterior / posterior.sum()
        points = ins_positions[step] + errors
        if valid[step]:
            residual = measurements[step] - predict(points)
            log_likelihood = -0.5 * np.einsum("gi,ij,gj->g", residual, inverse_covariance, residual)
            log_posterior = np.log(posterior + 1e-300) + log_likelihood
            log_posterior = log_posterior - log_posterior.max()
            posterior = np.exp(log_posterior)
            posterior = posterior / posterior.sum()
        if gnss_fixes is not None and step in gnss_fixes:
            offset = points - gnss_fixes[step]
            log_posterior = np.log(posterior + 1e-300) - 0.5 * np.sum(offset**2, axis=1) / gnss_sd_m**2
            log_posterior = log_posterior - log_posterior.max()
            posterior = np.exp(log_posterior)
            posterior = posterior / posterior.sum()
        estimates[step] = ins_positions[step] + posterior @ errors
    return estimates
