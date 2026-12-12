import os
import sys

# Let the tests import the project files from the folder above
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from checks import check_value
from validate_geometry import validate_geometry
from validate_md import validate_md
from validate_qmmm import validate_qmmm
from run_suite import run_suite, write_report


def test_check_value_passes_inside_tolerance():
    assert check_value("x", 1.0, 1.05, 0.1)["passed"]


def test_check_value_fails_outside_tolerance():
    assert not check_value("x", 1.0, 2.0, 0.1)["passed"]


def test_geometry_all_pass():
    assert all(r["passed"] for r in validate_geometry())


def test_geometry_wrong_reference_fails():
    results = validate_geometry(reference_energy=5.0)
    assert not results[0]["passed"]


def test_md_all_pass(tmp_path):
    results = validate_md(output_folder=str(tmp_path))
    assert len(results) == 7
    assert all(r["passed"] for r in results)


def test_qmmm_all_pass():
    assert all(r["passed"] for r in validate_qmmm())


def test_qmmm_wrong_baseline_fails():
    results = validate_qmmm(baseline_offset=0.5)
    assert not any(r["passed"] for r in results)


def test_suite_summary_and_report(tmp_path):
    summary = run_suite(output_folder=str(tmp_path))
    assert summary["systems_validated"] == 3
    assert summary["checks_run"] == 12
    assert summary["failures_detected"] == 0
    assert summary["failures_caught"] == 3

    report_path, _ = write_report(summary, output_folder=str(tmp_path))
    assert os.path.getsize(report_path) > 0