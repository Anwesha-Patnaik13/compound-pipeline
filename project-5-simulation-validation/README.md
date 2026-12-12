# Project 5: Simulation Validation Suite

Runs small simulations of a water molecule and automatically checks that the results are physically sensible. Each check compares a value with a reference and a tolerance, and reports PASS or FAIL.

## What is validated

| System | Checks | Tolerance |
|---|---|---|
| Geometry optimization (MM) | final energy, O-H bond, H-O-H angle | 1e-4 eV, 0.001 A, 0.1 deg |
| Short MD run (NVE, 500 fs) | energy conservation, average temperature, file integrity | 0.005 eV, 100 K, exact |
| QM/MM water pair | QM/MM energy vs pure MM and pure QM baselines | 0.02 eV |

## Results

- Systems validated: 3
- Checks run: 12
- Failures detected in real checks: 0
- Deliberate failures caught: 3 of 3 (wrong energy reference, wrong QM/MM baselines)
- Tests: 8 passed

## Run it

    pip install -r requirements.txt
    python run_suite.py
    python -m pytest tests -v

The report is written to `reports/validation_report.txt`.

## Honest limits

- The "QM" model is a stand-in (Morse-potential bonds), not a real quantum calculation. Real QM packages (tblite, PySCF) were not usable on the development laptop.
- The QM/MM pair has no coupling between the two waters, so it is a simplified QM/MM.
- One water molecule has few degrees of freedom, so the average temperature falls below the 300 K start value and the temperature tolerance is wide.
- NumPy is pinned to 2.2.6 because 2.4.6 crashed in linear algebra on the development laptop.