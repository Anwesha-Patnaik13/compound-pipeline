import shutil
import subprocess
from pathlib import Path


def run_shell_check(folder):
    """Run scripts/check_files.sh on a folder. Returns the FAIL lines,
    or None if bash is not available."""
    bash = shutil.which("bash")
    if bash is None:
        return None

    Path("reports/report.txt").unlink(missing_ok=True)

    # the script writes report.txt into the folder it runs from
    result = subprocess.run(
        [bash, "../scripts/check_files.sh", "../" + Path(folder).as_posix()],
        cwd="reports",
        capture_output=True,
        text=True,
    )

    if "Passed:" not in result.stdout:  # bash exists but did not run the script
        return None

    return [line.strip() for line in result.stdout.splitlines() if " FAIL " in line]