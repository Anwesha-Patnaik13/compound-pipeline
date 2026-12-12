import os

from validate_geometry import validate_geometry
from validate_md import validate_md
from validate_qmmm import validate_qmmm


def format_line(result):
    status = "PASS" if result["passed"] else "FAIL"
    return (f"{status} | {result['name']} | value {result['value']:.5f} | "
            f"reference {result['reference']:.5f} | tolerance {result['tolerance']}")


def run_suite(output_folder="reports"):
    """Run all validations and the deliberate failure cases. Returns a summary dictionary."""
    os.makedirs(output_folder, exist_ok=True)

    systems = {
        "water geometry optimization (MM)": validate_geometry(),
        "water MD run (NVE)": validate_md(output_folder=output_folder),
        "water pair QM/MM": validate_qmmm(),
    }

    # Deliberately broken cases: every one of these must FAIL
    broken_cases = validate_geometry(reference_energy=5.0)[:1] + validate_qmmm(baseline_offset=0.5)
    failures_caught = sum(1 for r in broken_cases if not r["passed"])

    all_results = [r for results in systems.values() for r in results]
    return {
        "systems": systems,
        "systems_validated": len(systems),
        "checks_run": len(all_results),
        "failures_detected": sum(1 for r in all_results if not r["passed"]),
        "broken_cases": broken_cases,
        "failures_caught": failures_caught,
    }


def write_report(summary, output_folder="reports"):
    lines = ["SIMULATION VALIDATION REPORT", ""]
    for system_name, results in summary["systems"].items():
        lines.append(system_name)
        lines.extend("  " + format_line(r) for r in results)
        lines.append("")

    lines.append("Deliberately broken cases (each must FAIL)")
    lines.extend("  " + format_line(r) for r in summary["broken_cases"])
    lines.append("")
    lines.append("SUMMARY")
    lines.append(f"  Systems validated: {summary['systems_validated']}")
    lines.append(f"  Checks run: {summary['checks_run']}")
    lines.append(f"  Failures detected in real checks: {summary['failures_detected']}")
    lines.append(f"  Deliberate failures caught: {summary['failures_caught']} of {len(summary['broken_cases'])}")

    report_path = os.path.join(output_folder, "validation_report.txt")
    with open(report_path, "w") as report_file:
        report_file.write("\n".join(lines) + "\n")
    return report_path, lines


if __name__ == "__main__":
    summary = run_suite()
    report_path, lines = write_report(summary)
    print("\n".join(lines))
    print()
    print("Report saved to", report_path)