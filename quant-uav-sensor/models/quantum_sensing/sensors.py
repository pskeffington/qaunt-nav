import math
from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class SensorArchitecture:
    name: str
    role: str
    noise_density_t_per_rthz: float
    measurement_bandwidth_hz: float
    heading_amplitude_t: float
    polar_dead_zone_deg: float
    equatorial_dead_zone_deg: float
    absolute_scale_residual_t: float
    thermal_coefficient_t_per_k: float
    thermal_residual_k: float
    calibration_residual_t: float
    attitude_sigma_rad: float
    mount_axis: tuple
    mass_g: float
    power_w: float
    cost_usd: float | None
    basis: dict = field(default_factory=dict)


def architecture_from_config(name, mapping):
    values = dict(mapping)
    basis = values.pop("basis", {})
    cost = values.pop("cost_usd", None)
    values["mount_axis"] = tuple(values["mount_axis"])
    return SensorArchitecture(name=name, cost_usd=cost, basis=basis, **values)


def attitude_matrices(roll_rad, pitch_rad, yaw_rad):
    roll = np.atleast_1d(np.asarray(roll_rad, dtype=float))
    pitch = np.atleast_1d(np.asarray(pitch_rad, dtype=float))
    yaw = np.atleast_1d(np.asarray(yaw_rad, dtype=float))
    count = roll.size
    cr, sr = np.cos(roll), np.sin(roll)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    rot_x = np.zeros((count, 3, 3))
    rot_y = np.zeros((count, 3, 3))
    rot_z = np.zeros((count, 3, 3))
    rot_x[:, 0, 0] = 1.0
    rot_x[:, 1, 1], rot_x[:, 1, 2], rot_x[:, 2, 1], rot_x[:, 2, 2] = cr, sr, -sr, cr
    rot_y[:, 1, 1] = 1.0
    rot_y[:, 0, 0], rot_y[:, 0, 2], rot_y[:, 2, 0], rot_y[:, 2, 2] = cp, -sp, sp, cp
    rot_z[:, 2, 2] = 1.0
    rot_z[:, 0, 0], rot_z[:, 0, 1], rot_z[:, 1, 0], rot_z[:, 1, 1] = cy, sy, -sy, cy
    return np.einsum("nij,njk,nkl->nil", rot_x, rot_y, rot_z)


def body_field_directions(inclination_rad, roll_rad, pitch_rad, yaw_rad):
    field_ned = np.array([math.cos(inclination_rad), 0.0, math.sin(inclination_rad)])
    return np.einsum("nij,j->ni", attitude_matrices(roll_rad, pitch_rad, yaw_rad), field_ned)


def sample_attitudes(samples, attitude_halfwidth_rad, seed):
    generator = np.random.default_rng(seed)
    roll = generator.uniform(-attitude_halfwidth_rad, attitude_halfwidth_rad, samples)
    pitch = generator.uniform(-attitude_halfwidth_rad, attitude_halfwidth_rad, samples)
    yaw = generator.uniform(0.0, 2.0 * math.pi, samples)
    return roll, pitch, yaw


def heading_error_t(cosine_to_axis, amplitude_t):
    return amplitude_t * (2.0 * np.asarray(cosine_to_axis, dtype=float) ** 2 - 1.0)


def dead_zone_mask(directions, mount_axis, polar_halfwidth_deg, equatorial_halfwidth_deg):
    cosines = directions @ np.asarray(mount_axis, dtype=float)
    absolute = np.abs(cosines)
    mask = np.zeros(absolute.shape, dtype=bool)
    if polar_halfwidth_deg > 0.0:
        mask |= absolute > math.cos(math.radians(polar_halfwidth_deg))
    if equatorial_halfwidth_deg > 0.0:
        mask |= absolute < math.sin(math.radians(equatorial_halfwidth_deg))
    return mask, cosines


def dead_zone_fraction(architecture, inclination_rad, attitude_halfwidth_rad, samples, seed, mount_axis=None):
    axis = architecture.mount_axis if mount_axis is None else mount_axis
    roll, pitch, yaw = sample_attitudes(samples, attitude_halfwidth_rad, seed)
    directions = body_field_directions(inclination_rad, roll, pitch, yaw)
    mask, _ = dead_zone_mask(directions, axis, architecture.polar_dead_zone_deg, architecture.equatorial_dead_zone_deg)
    return float(np.mean(mask))


def heading_residual_statistics(amplitude_t, inclination_rad, attitude_halfwidth_rad, samples, seed, mount_axis):
    roll, pitch, yaw = sample_attitudes(samples, attitude_halfwidth_rad, seed)
    directions = body_field_directions(inclination_rad, roll, pitch, yaw)
    cosines = directions @ np.asarray(mount_axis, dtype=float)
    errors = heading_error_t(cosines, amplitude_t)
    return {
        "mean_t": float(np.mean(errors)),
        "std_about_mean_t": float(np.std(errors)),
        "peak_to_peak_t": float(np.max(errors) - np.min(errors)),
    }
