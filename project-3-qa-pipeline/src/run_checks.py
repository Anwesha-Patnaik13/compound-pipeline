import argparse
import sys
from pathlib import Path

from Bio.PDB import PDBParser

from bond_check import find_bond_errors
from chem_check import find_chem_problems
from clash_check import find_clashes
from docking_check import find_docking_problems
from input_check import check_input
from rama_check import find_rama_outliers
from report import write_report
from shell_check import run_shell_check

parser = argparse.ArgumentParser()
parser.add_argument("--pdb", default="data/1ubq.pdb")
parser.add_argument("--ligands", default="data/ligands.csv")
parser.add_argument("--docking", default="data/docking")
args = parser.parse_args()
Path("reports").mkdir(exist_ok=True)

pdb_path = Path(args.pdb)
name = pdb_path.stem

results = {"Input check": check_input(pdb_path)}

if not results["Input check"]:
    structure = PDBParser(QUIET=True).get_structure(name, str(pdb_path))
    results["Clashes"] = find_clashes(structure)
    results["Bond length errors"] = find_bond_errors(structure)
    results["Ramachandran outliers"] = find_rama_outliers(structure)

results["Chemistry checks"], ligand_count = find_chem_problems(args.ligands)
results["Docking checks"], pose_count = find_docking_problems(args.docking)

shell_fails = run_shell_check(args.docking)
if shell_fails is not None:
    results["Shell file check"] = shell_fails

status = write_report(name, results, Path("reports") / f"{name}_report.txt")

print(f"{name}: {status}")
for check, defects in results.items():
    print(f"  {check}: {len(defects)}")
if shell_fails is None:
    print("  Shell file check: SKIPPED (bash not available)")
print(f"  Ligands checked: {ligand_count}, docking poses checked: {pose_count}")

sys.exit(0 if status == "PASS" else 1)