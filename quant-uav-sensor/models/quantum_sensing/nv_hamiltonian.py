import math

import numpy as np

from .constants import ELECTRON_GYROMAGNETIC_HZ_PER_T, NV_ZERO_FIELD_SPLITTING_HZ


def spin_one_operators():
    sx = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 1.0], [0.0, 1.0, 0.0]], dtype=complex) / math.sqrt(2.0)
    sy = np.array([[0.0, -1.0j, 0.0], [1.0j, 0.0, -1.0j], [0.0, 1.0j, 0.0]], dtype=complex) / math.sqrt(2.0)
    sz = np.diag([1.0, 0.0, -1.0]).astype(complex)
    return sx, sy, sz


def nv_hamiltonian_hz(
    field_t,
    strain_e_hz=0.0,
    zero_field_splitting_hz=NV_ZERO_FIELD_SPLITTING_HZ,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    sx, sy, sz = spin_one_operators()
    bx, by, bz = field_t
    axial = zero_field_splitting_hz * (sz @ sz)
    strain = strain_e_hz * (sx @ sx - sy @ sy)
    zeeman = gamma_hz_per_t * (bx * sx + by * sy + bz * sz)
    return axial + strain + zeeman


def transition_frequencies_hz(
    field_t,
    strain_e_hz=0.0,
    zero_field_splitting_hz=NV_ZERO_FIELD_SPLITTING_HZ,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    hamiltonian = nv_hamiltonian_hz(field_t, strain_e_hz, zero_field_splitting_hz, gamma_hz_per_t)
    energies, vectors = np.linalg.eigh(hamiltonian)
    ground_index = int(np.argmax(np.abs(vectors[1, :]) ** 2))
    excitations = [energies[k] - energies[ground_index] for k in range(3) if k != ground_index]
    return np.sort(np.real(np.array(excitations)))


def axial_transition_frequencies_hz(
    axial_field_t,
    strain_e_hz=0.0,
    zero_field_splitting_hz=NV_ZERO_FIELD_SPLITTING_HZ,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    half_splitting = math.sqrt(strain_e_hz**2 + (gamma_hz_per_t * axial_field_t) ** 2)
    return np.array([zero_field_splitting_hz - half_splitting, zero_field_splitting_hz + half_splitting])


def transverse_closed_form_transitions_hz(
    transverse_field_t,
    zero_field_splitting_hz=NV_ZERO_FIELD_SPLITTING_HZ,
    gamma_hz_per_t=ELECTRON_GYROMAGNETIC_HZ_PER_T,
):
    coupling = gamma_hz_per_t * transverse_field_t
    lower = 0.5 * zero_field_splitting_hz + math.sqrt(0.25 * zero_field_splitting_hz**2 + coupling**2)
    upper = math.sqrt(zero_field_splitting_hz**2 + 4.0 * coupling**2)
    return np.array([lower, upper])
