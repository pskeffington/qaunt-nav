import numpy as np

from .constants import EARTH_RADIUS_M, MU0_OVER_4PI_T_M_PER_A


def loop_dipole_moment_a_m2(current_a, loop_area_m2):
    return current_a * loop_area_m2


def on_axis_dipole_field_t(moment_a_m2, distance_m):
    return MU0_OVER_4PI_T_M_PER_A * 2.0 * moment_a_m2 / distance_m**3


def broadside_dipole_field_t(moment_a_m2, distance_m):
    return MU0_OVER_4PI_T_M_PER_A * moment_a_m2 / distance_m**3


def standoff_for_threshold_m(moment_a_m2, threshold_t, on_axis=True):
    factor = 2.0 if on_axis else 1.0
    return (MU0_OVER_4PI_T_M_PER_A * factor * moment_a_m2 / threshold_t) ** (1.0 / 3.0)


def square_loop_axial_field_t(current_a, side_m, distance_m, segments_per_side=400):
    half_side = 0.5 * side_m
    corners = np.array(
        [
            [-half_side, -half_side, 0.0],
            [half_side, -half_side, 0.0],
            [half_side, half_side, 0.0],
            [-half_side, half_side, 0.0],
        ]
    )
    fractions = (np.arange(segments_per_side) + 0.5) / segments_per_side
    observation_point = np.array([0.0, 0.0, distance_m])
    accumulated = np.zeros(3)
    for corner_index in range(4):
        start_point = corners[corner_index]
        end_point = corners[(corner_index + 1) % 4]
        segment = end_point - start_point
        midpoints = start_point[np.newaxis, :] + fractions[:, np.newaxis] * segment[np.newaxis, :]
        elements = np.broadcast_to(segment / segments_per_side, midpoints.shape)
        separations = observation_point[np.newaxis, :] - midpoints
        magnitudes_cubed = np.linalg.norm(separations, axis=1) ** 3
        accumulated += np.sum(np.cross(elements, separations) / magnitudes_cubed[:, np.newaxis], axis=0)
    return MU0_OVER_4PI_T_M_PER_A * current_a * accumulated[2]


def earth_dipole_radial_gradient_t_per_m(field_t, radius_m=EARTH_RADIUS_M):
    return 3.0 * field_t / radius_m


def gradient_induced_error_t(gradient_t_per_m, displacement_m):
    return abs(gradient_t_per_m * displacement_m)


def attitude_induced_vector_error_t(field_t, angle_rad):
    return abs(field_t * angle_rad)


def attitude_angle_for_error_rad(error_t, field_t):
    return error_t / field_t
