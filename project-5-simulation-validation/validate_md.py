import os
import numpy as np
from ase.io import read

from run_md import run_md, TARGET_TEMPERATURE, N_STEPS, WRITE_INTERVAL
from checks import check_value

ENERGY_DRIFT_TOLERANCE = 0.005     # eV, max change of total energy
TEMPERATURE_TOLERANCE = 100.0      # K, average temperature vs target
EXPECTED_COLUMNS = 6
EXPECTED_ROWS = N_STEPS // WRITE_INTERVAL + 1   # 101


def check_energy_and_temperature(log_path):
    """Check energy conservation and average temperature from the log file."""
    data = np.loadtxt(log_path, delimiter=",", skiprows=1)
    total_energy = data[:, 4]
    temperature = data[:, 5]

    max_drift = np.max(np.abs(total_energy - total_energy[0]))
    average_temperature = np.mean(temperature)

    return [
        check_value("max total energy drift (eV)", max_drift, 0.0, ENERGY_DRIFT_TOLERANCE),
        check_value("average temperature (K)", average_temperature, TARGET_TEMPERATURE, TEMPERATURE_TOLERANCE),
    ]


def check_file_integrity(log_path, traj_path):
    """Check that the output files exist, are not empty, and have the right shape."""
    results = []

    for name, path in [("log file", log_path), ("trajectory file", traj_path)]:
        ok = os.path.exists(path) and os.path.getsize(path) > 0
        results.append(check_value(name + " exists and not empty", 1 if ok else 0, 1, 0))

    with open(log_path) as log_file:
        lines = log_file.read().strip().split("\n")
    columns = len(lines[0].split(","))
    rows = len(lines) - 1
    results.append(check_value("log columns", columns, EXPECTED_COLUMNS, 0))
    results.append(check_value("log rows", rows, EXPECTED_ROWS, 0))

    frames = len(read(traj_path, index=":"))
    results.append(check_value("trajectory frames", frames, EXPECTED_ROWS, 0))

    return results


def validate_md(output_folder="reports"):
    """Run the MD and return all check results."""
    log_path, traj_path = run_md(output_folder=output_folder)
    return check_energy_and_temperature(log_path) + check_file_integrity(log_path, traj_path)


if __name__ == "__main__":
    for result in validate_md():
        status = "PASS" if result["passed"] else "FAIL"
        print(status, result["name"], "value", round(result["value"], 5),
              "reference", result["reference"], "tolerance", result["tolerance"])