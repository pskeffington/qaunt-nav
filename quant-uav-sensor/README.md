# quant-uav-sensor

Compact quantum magnetometry module for civilian UAV survey. Version 0.2.0 (M00 to M02 complete; M03 evaluated, gate not closed). No hardware has been built or measured. No quantum advantage is claimed.

## Layout

- research/: M03 report (markdown and PDF), reference crosswalk, patent register, regulatory and safety register.
- architecture/: sensor comparison, component register, uncertainty budget, instrumentation contract, JSON Schemas.
- models/quantum_sensing/: physics, estimation, platform, budget, record and navigation modules (Python).
- simulations/: configuration files and experiment drivers; results are written to results/ and figures/.
- tests/: 47 unit and regression tests.
- validation/: independent reproduction of M01 and M02 results, M03 checks, golden values.
- docs/: M00 to M02 documents and errata to v0.1.0.
- ROADMAP.md, CHANGELOG.md, VERSION.

## Reproduce (from the repository root)

    export PYTHONPATH=models
    python3 -m unittest discover -s tests -p "test_*.py"
    python3 simulations/run_m01_nv_noise_validation.py
    python3 simulations/run_m01_budget_validation.py
    python3 simulations/run_architecture_comparison.py
    python3 simulations/run_experiment_design.py
    python3 simulations/run_navigation_experiments.py architectures
    python3 simulations/run_navigation_experiments.py sweeps
    python3 simulations/run_navigation_experiments.py maperror
    python3 simulations/run_navigation_experiments.py scenario
    python3 validation/independent_reproduction.py

Requirements: Python 3.12, numpy, scipy, matplotlib (requirements.txt). Tested with numpy 2.5.4, scipy 1.18.1.

Navigation runs take about 45 seconds per part on the reference container. Seeds are fixed in each configuration file.

## Status

- Verified: 34 reproduction checks pass; 3 are corrected (E03 in docs/ERRATA.md); 47 tests pass.
- Not verified: vendor cost and head-only mass; export classification; laser safety; patent freedom to operate; aviation citations; secular-variation magnitudes.
- Not started: laboratory measurement (M04), flight testing (M05), independent review (M06).
