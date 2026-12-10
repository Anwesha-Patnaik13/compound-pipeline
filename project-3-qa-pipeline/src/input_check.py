from pathlib import Path


def check_input(path):
    path = Path(path)
    if not path.exists():
        return [f"file not found: {path}"]

    problems = []
    lines = path.read_text().splitlines()
    if not any(line.startswith("ATOM") for line in lines):
        problems.append("no ATOM records")
    if not any(line.startswith("END") for line in lines):
        problems.append("no END record")
    return problems