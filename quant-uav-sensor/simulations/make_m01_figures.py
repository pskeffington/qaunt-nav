from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from quantum_sensing import constants
from quantum_sensing.odmr import lorentzian_dip
from quantum_sensing.platform_interference import loop_dipole_moment_a_m2, on_axis_dipole_field_t, square_loop_axial_field_t
from quantum_sensing.shot_noise import field_sensitivity_t_per_rthz, slope_point_offset_hz

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
GAMMA = constants.ELECTRON_GYROMAGNETIC_HZ_PER_T
BLUE = "#0072B2"
ORANGE = "#E69F00"
GREEN = "#009E73"
VERMILLION = "#D55E00"
SKY = "#56B4E9"
BLACK = "#000000"

plt.rcParams.update({"font.size": 7, "axes.linewidth": 0.6, "lines.linewidth": 1.0, "savefig.dpi": 300})


def figure_one():
    fig, axes = plt.subplots(1, 2, figsize=(6.35, 2.7))
    fwhm, contrast = 3.0e5, 0.03
    detuning = np.linspace(-1.5 * fwhm, 1.5 * fwhm, 801)
    axes[0].plot(detuning / 1e3, 1.0 - contrast * lorentzian_dip(detuning, 0.0, fwhm), color=BLUE)
    offset = slope_point_offset_hz(fwhm)
    for sign in (1, -1):
        axes[0].axvline(sign * offset / 1e3, color=VERMILLION, linestyle="--", linewidth=0.8)
    axes[0].set_xlabel("Detuning from resonance (kHz)")
    axes[0].set_ylabel("Normalized fluorescence")
    axes[0].set_title("(a) ODMR line, FWHM 300 kHz, contrast 0.03", fontsize=7)
    fields = np.linspace(-100e-6, 100e-6, 401)
    for strain, colour in ((0.0, BLACK), (4.0e6, ORANGE), (11.0e6, GREEN)):
        splitting = 2.0 * np.sqrt(strain**2 + (GAMMA * fields) ** 2)
        axes[1].plot(fields * 1e6, splitting / 1e6, color=colour, label=f"E = {strain / 1e6:.0f} MHz")
    axes[1].plot(fields * 1e6, 2.0 * GAMMA * np.abs(fields) / 1e6, color=SKY, linestyle=":", label="linear model")
    axes[1].set_xlabel("Axial field (uT)")
    axes[1].set_ylabel("Resonance splitting (MHz)")
    axes[1].set_title("(b) Splitting versus field and strain", fontsize=7)
    axes[1].legend(frameon=False, fontsize=6)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig1_nv_lineshape_and_strain.png")
    plt.close(fig)


def figure_two():
    fig, axis = plt.subplots(figsize=(6.35, 2.8))
    rates = np.logspace(12, 18, 61)
    for (fwhm, contrast), colour, label in (
        ((1e5, 0.10), BLUE, "FWHM 0.1 MHz, C 0.10"),
        ((3e5, 0.03), ORANGE, "FWHM 0.3 MHz, C 0.03"),
        ((1e6, 0.03), VERMILLION, "FWHM 1 MHz, C 0.03"),
    ):
        sensitivity = [field_sensitivity_t_per_rthz(fwhm, contrast, rate, GAMMA) for rate in rates]
        axis.loglog(rates, np.array(sensitivity) * 1e12, color=colour, label=label)
    for level in (1.0, 10.0, 100.0):
        axis.axhline(level, color=BLACK, linestyle=":", linewidth=0.6)
    axis.set_xlabel("Detected photon rate (s$^{-1}$)")
    axis.set_ylabel("Shot-noise sensitivity (pT/sqrt(Hz))")
    axis.legend(frameon=False, fontsize=6)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig2_shot_noise_sensitivity.png")
    plt.close(fig)


def figure_three():
    fig, axis = plt.subplots(figsize=(6.35, 2.8))
    moment = loop_dipole_moment_a_m2(20.0, 0.075**2)
    distances = np.logspace(np.log10(0.2), np.log10(5.0), 120)
    axis.loglog(distances, on_axis_dipole_field_t(moment, distances) * 1e9, color=BLUE, label="dipole model, on axis")
    numeric = [abs(square_loop_axial_field_t(20.0, 0.075, d)) * 1e9 for d in (0.4, 1.0, 3.0)]
    axis.loglog([0.4, 1.0, 3.0], numeric, "o", color=VERMILLION, markersize=3, label="Biot-Savart square loop")
    for level in (0.1, 1.0, 10.0):
        axis.axhline(level, color=BLACK, linestyle=":", linewidth=0.6)
    axis.set_xlabel("Distance from 20 A, 75 mm square loop (m)")
    axis.set_ylabel("Field magnitude (nT)")
    axis.legend(frameon=False, fontsize=6)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig3_platform_interference.png")
    plt.close(fig)


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    figure_one()
    figure_two()
    figure_three()


if __name__ == "__main__":
    main()
