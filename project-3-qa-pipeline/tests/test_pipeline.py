import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def run_pipeline(*args):
    return subprocess.run(
        [sys.executable, "src/run_checks.py", *args],
        cwd=PROJECT,
        capture_output=True,
        text=True,
    )


def test_good_structure_passes():
    assert run_pipeline().returncode == 0


def test_bad_structure_fails():
    result = run_pipeline("--pdb", "data/1ubq_bad.pdb")
    assert result.returncode == 1
    assert "Clashes: 3" in result.stdout


def test_bad_ligand_fails():
    result = run_pipeline("--ligands", "data/ligands_bad.csv")
    assert result.returncode == 1
    assert "Chemistry checks: 1" in result.stdout


def test_missing_pdb_fails():
    result = run_pipeline("--pdb", "data/missing.pdb")
    assert result.returncode == 1
    assert "Input check: 1" in result.stdout


def test_empty_docking_file_fails():
    result = run_pipeline("--docking", "data/docking_bad")
    assert result.returncode == 1
    assert "Shell file check: 1" in result.stdout