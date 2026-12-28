import numpy as np
from scipy import stats


def critical_value(sample_size, alpha):
    return stats.f.isf(alpha, sample_size - 1, sample_size - 1)


def variance_ratio_power(sample_size, variance_ratio, alpha=0.05):
    critical = critical_value(sample_size, alpha)
    return float(stats.f.sf(critical / variance_ratio, sample_size - 1, sample_size - 1))


def minimum_sample_size(variance_ratio, target_power=0.8, alpha=0.05, maximum_size=2000):
    for sample_size in range(3, maximum_size + 1):
        if variance_ratio_power(sample_size, variance_ratio, alpha) >= target_power:
            return sample_size
    return None


def simulated_variance_ratio_power(sample_size, variance_ratio, alpha=0.05, trials=200000, seed=0):
    generator = np.random.default_rng(seed)
    classical = generator.normal(0.0, np.sqrt(variance_ratio), size=(trials, sample_size))
    quantum = generator.normal(0.0, 1.0, size=(trials, sample_size))
    statistic = classical.var(axis=1, ddof=1) / quantum.var(axis=1, ddof=1)
    return float(np.mean(statistic > critical_value(sample_size, alpha)))


def noise_density_test_power(averages, true_to_threshold_ratio, alpha=0.05):
    dof = 2 * averages
    lower_critical = stats.chi2.ppf(alpha, dof)
    return float(stats.chi2.cdf(lower_critical / true_to_threshold_ratio**2, dof))


def minimum_averages_for_noise_test(true_to_threshold_ratio, target_power=0.8, alpha=0.05, maximum=100000):
    averages = 1
    while averages <= maximum:
        if noise_density_test_power(averages, true_to_threshold_ratio, alpha) >= target_power:
            return averages
        averages = averages + 1 if averages < 50 else int(averages * 1.02) + 1
    return None


def noise_ratio_power(averages, ratio_squared, alpha=0.05):
    dof = 2 * averages
    critical = stats.f.isf(alpha, dof, dof)
    return float(stats.f.sf(critical / ratio_squared, dof, dof))


def minimum_averages_for_ratio(ratio_squared, target_power=0.8, alpha=0.05, maximum=100000):
    averages = 1
    while averages <= maximum:
        if noise_ratio_power(averages, ratio_squared, alpha) >= target_power:
            return averages
        averages = averages + 1 if averages < 50 else int(averages * 1.02) + 1
    return None
