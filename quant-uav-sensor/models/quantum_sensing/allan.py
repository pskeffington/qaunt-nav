import numpy as np


def overlapping_allan_deviation(samples, sample_interval_s, cluster_sizes):
    centred = np.asarray(samples, dtype=float)
    centred = centred - centred.mean()
    cumulative = np.concatenate(([0.0], np.cumsum(centred)))
    deviations = []
    for cluster in cluster_sizes:
        block_means = (cumulative[cluster:] - cumulative[:-cluster]) / cluster
        differences = block_means[cluster:] - block_means[:-cluster]
        deviations.append(np.sqrt(0.5 * np.mean(differences**2)))
    taus = np.asarray(cluster_sizes, dtype=float) * sample_interval_s
    return taus, np.asarray(deviations)


def nonoverlapping_allan_deviation(samples, sample_interval_s, cluster_sizes):
    values = np.asarray(samples, dtype=float)
    deviations = []
    for cluster in cluster_sizes:
        usable = (values.size // cluster) * cluster
        block_means = values[:usable].reshape(-1, cluster).mean(axis=1)
        differences = np.diff(block_means)
        deviations.append(np.sqrt(0.5 * np.mean(differences**2)))
    taus = np.asarray(cluster_sizes, dtype=float) * sample_interval_s
    return taus, np.asarray(deviations)


def white_noise_allan_reference(amplitude_spectral_density, taus):
    return amplitude_spectral_density / np.sqrt(2.0 * np.asarray(taus, dtype=float))
