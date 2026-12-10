def write_report(name, results, path):
    total = sum(len(defects) for defects in results.values())
    status = "PASS" if total == 0 else "FAIL"

    lines = [f"Structure: {name}", f"Result: {status}", f"Total defects: {total}", ""]
    for check, defects in results.items():
        lines.append(f"{check}: {len(defects)}")
        for defect in defects:
            lines.append(f"  {defect}")

    path.write_text("\n".join(lines) + "\n")
    return status