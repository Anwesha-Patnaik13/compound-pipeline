import csv
import math
from pathlib import Path

THRESHOLD = 2.0  # Angstrom, a pose this close to the crystal ligand counts as correct
N_POSES = 20


def find_docking_problems(folder):
    folder = Path(folder)
    table = folder / "validation_results.csv"
    pdbqt = folder / "docked_v2.pdbqt"

    problems = [f"missing file: {f.name}" for f in (table, pdbqt) if not f.exists()]
    if problems:
        return problems, 0

    with open(table, newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != N_POSES:
        problems.append(f"expected {N_POSES} poses, found {len(rows)}")

    rmsds = [float(row["RMSD_A"]) for row in rows]
    for row, rmsd in zip(rows, rmsds):
        if not (math.isfinite(rmsd) and 0 <= rmsd < 50):
            problems.append(f"pose {row['Pose']}: RMSD {rmsd} is out of range")

    if rmsds and min(rmsds) >= THRESHOLD:
        problems.append(f"no pose within {THRESHOLD} A of the crystal ligand")

    return problems, len(rows)