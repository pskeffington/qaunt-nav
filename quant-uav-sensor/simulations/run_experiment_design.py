import csv
import json
from pathlib import Path

from quantum_sensing.statistics_design import minimum_averages_for_noise_test, minimum_averages_for_ratio, minimum_sample_size, noise_density_test_power, variance_ratio_power

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def main():
    rows = []
    for ratio in (0.3, 0.5, 0.7, 0.9):
        averages = minimum_averages_for_noise_test(ratio, 0.8, 0.05)
        rows.append({"hypothesis": "H1 noise-density threshold (NV module)", "effect": f"true/threshold = {ratio}", "test": "one-sided chi-square, alpha 0.05, power 0.8", "minimum_units": averages, "unit": "Welch averages (2K dof)", "power_at_minimum": noise_density_test_power(averages, ratio, 0.05)})
    for ratio_squared, label in ((4.0, "eta ratio 2"), (2.0, "eta ratio 1.41")):
        averages = minimum_averages_for_ratio(ratio_squared, 0.8, 0.05)
        rows.append({"hypothesis": "H2 S-product comparison (alkali versus NV)", "effect": label, "test": "F(2K,2K), one-sided alpha 0.05, power 0.8", "minimum_units": averages, "unit": "Welch averages per arm", "power_at_minimum": ""})
    for ratio in (2.0, 4.0):
        rows.append({"hypothesis": "H3 paired variance-ratio test (quantum versus classical)", "effect": f"variance ratio {ratio}", "test": "F(n-1,n-1), one-sided alpha 0.05, power 0.8", "minimum_units": minimum_sample_size(ratio, 0.8, 0.05), "unit": "trials per arm", "power_at_minimum": variance_ratio_power(minimum_sample_size(ratio, 0.8, 0.05), ratio)})
    for ratio in (5.0, 10.0):
        rows.append({"hypothesis": "H4 environment-variance dominance", "effect": f"environment/sensor variance ratio {ratio}", "test": "F(n-1,n-1), one-sided alpha 0.05, power 0.8", "minimum_units": minimum_sample_size(ratio, 0.8, 0.05), "unit": "trials per arm", "power_at_minimum": variance_ratio_power(minimum_sample_size(ratio, 0.8, 0.05), ratio)})
    with (RESULTS / "experiment_design_power.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(rows, indent=1, default=float)[:1500])


if __name__ == "__main__":
    main()
