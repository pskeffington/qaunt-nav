import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
BLUE, ORANGE, GREEN, VERMILLION, SKY, BLACK, PURPLE, GREY, YELLOW = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#000000", "#CC79A7", "#999999", "#F0E442"
plt.rcParams.update({"font.size": 7, "axes.linewidth": 0.6, "lines.linewidth": 1.0, "savefig.dpi": 300})


def rows_of(name):
    with (ROOT / name).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def figure_navigation():
    rows = rows_of("results/navigation_architectures.csv")
    labels = ["rb87_scalar", "nv_scalar", "fluxgate_total_field", "fluxgate_vector_att1e-5", "fluxgate_vector_att1e-4", "fluxgate_vector_att1e-3"]
    short = ["Rb", "NV", "FG total", "FG vec 1e-5", "FG vec 1e-4", "FG vec 1e-3"]
    colours = [BLUE, ORANGE, GREEN, SKY, VERMILLION, BLACK]
    fig, axes = plt.subplots(1, 2, figsize=(6.35, 2.6))
    for axis, mapname, title in ((axes[0], "local_gradient", "(a) local map, realised 0.08 nT/m"), (axes[1], "regional_gradient", "(b) regional map, realised 0.05 nT/m")):
        subset = {row["architecture"]: (float(row["pf_rms_m_mean"]), float(row["pf_rms_m_sd"])) for row in rows if row["map"] == mapname}
        ins = float(next(row["ins_only_rms_m_mean"] for row in rows if row["map"] == mapname))
        means = [subset[label][0] for label in labels]
        errors = [subset[label][1] for label in labels]
        axis.bar(range(len(labels)), means, yerr=errors, color=colours, capsize=2, error_kw={"linewidth": 0.6})
        axis.axhline(ins, color=GREY, linestyle=":", linewidth=0.9)
        axis.set_xticks(range(len(labels)))
        axis.set_xticklabels(short, rotation=35, ha="right", fontsize=5.5)
        axis.set_ylabel("Horizontal RMS error (m)")
        axis.set_title(title, fontsize=7)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig4_navigation_architectures.png")
    plt.close(fig)


def figure_budget():
    budget = rows_of("architecture/uncertainty_budget.csv")
    archs = ["rb87_scalar_qtfm_class", "nv_ensemble_scalar", "fluxgate_total_field_mag3_class", "fluxgate_vector_mag3_class"]
    names = ["Rb-87 scalar", "NV scalar", "FG total field", "FG vector (1e-4 rad)"]
    terms = []
    for arch in archs:
        for row in budget:
            if row["architecture"] == arch and row["term"] != "TOTAL_RSS" and row["term"] not in terms:
                terms.append(row["term"])
    palette = [BLUE, ORANGE, GREEN, SKY, VERMILLION, BLACK, PURPLE, GREY, YELLOW]
    fig, axis = plt.subplots(figsize=(6.35, 2.9))
    x = np.arange(len(archs))
    bottom = np.zeros(len(archs))
    for index, term in enumerate(terms):
        values = []
        for arch in archs:
            match = [float(r["standard_uncertainty_nt"]) for r in budget if r["architecture"] == arch and r["term"] == term]
            values.append(match[0] ** 2 if match else 0.0)
        values = np.array(values)
        axis.bar(x, values, bottom=bottom, color=palette[index % len(palette)], label=term.replace("_", " "))
        bottom += values
    axis.axhline(0.01, color=BLACK, linestyle=":", linewidth=0.8)
    axis.set_yscale("log")
    axis.set_xticks(x)
    axis.set_xticklabels(names, fontsize=6)
    axis.set_ylabel("Variance contribution (nT$^2$, log scale)")
    axis.legend(frameon=False, fontsize=4.5, ncol=2, loc="lower right")
    axis.set_title("Stacked variance budget; dotted line marks (0.1 nT)$^2$", fontsize=7)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig5_uncertainty_budget.png")
    plt.close(fig)


def figure_dead_zone():
    dead = rows_of("results/dead_zone_fractions.csv")
    fig, axis = plt.subplots(figsize=(6.35, 2.4))
    for mount, colour in (("vertical_down", BLUE), ("horizontal_forward", ORANGE)):
        selected = [r for r in dead if r["architecture"] == "rb87_scalar_qtfm_class" and r["mount"] == mount]
        axis.plot([float(r["attitude_halfwidth_deg"]) for r in selected], [100 * float(r["dead_zone_fraction"]) for r in selected], "o-", color=colour, label=f"Rb-87, {mount.replace('_', ' ')}")
    axis.set_xlabel("Attitude envelope half-width (deg)")
    axis.set_ylabel("Samples in dead zone (%)")
    axis.set_ylim(-2, 25)
    axis.legend(frameon=False, fontsize=6)
    axis.set_title("Equatorial dead zone plus or minus 7 deg; field inclination 60 deg", fontsize=7)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig6_dead_zone_mount.png")
    plt.close(fig)


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    figure_navigation()
    figure_budget()
    figure_dead_zone()
    print("figures 4 to 6 written")
