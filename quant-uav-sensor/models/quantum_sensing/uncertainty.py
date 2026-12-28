import math

import numpy as np


def draw_term(term, count, generator):
    if term["distribution"] == "normal":
        return generator.normal(0.0, term["standard_t"], count)
    if term["distribution"] == "uniform":
        return generator.uniform(-term["bound_t"], term["bound_t"], count)
    raise ValueError(f"unsupported distribution: {term['distribution']}")


def standard_uncertainty_t(term):
    if term["distribution"] == "normal":
        return float(term["standard_t"])
    if term["distribution"] == "uniform":
        return float(term["bound_t"]) / math.sqrt(3.0)
    raise ValueError(f"unsupported distribution: {term['distribution']}")


def rss_standard_uncertainty_t(terms):
    return math.sqrt(sum(standard_uncertainty_t(term) ** 2 for term in terms))


def variance_shares(terms):
    variances = {term["name"]: standard_uncertainty_t(term) ** 2 for term in terms}
    total = sum(variances.values())
    return {name: value / total for name, value in variances.items()}


def monte_carlo_budget(terms, samples, seed):
    generator = np.random.default_rng(seed)
    total = np.zeros(samples)
    for term in terms:
        total += draw_term(term, samples, generator)
    return {
        "samples": samples,
        "std_t": float(np.std(total)),
        "rms_t": float(np.sqrt(np.mean(total**2))),
        "p95_abs_t": float(np.percentile(np.abs(total), 95.0)),
        "rss_analytic_t": rss_standard_uncertainty_t(terms),
    }
