# validate.py - run the SQL checks in validate.sql

import re
from pathlib import Path

VALIDATE_FILE = Path(__file__).with_name("validate.sql")

# These checks only inform us. They do not count as failures.
INFO_ONLY = {"lipinski_flag"}


def read_checks():
    # Split the SQL file into {check name: SQL text}
    text = VALIDATE_FILE.read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.MULTILINE)
    # parts looks like: [header, name1, sql1, name2, sql2, ...]
    return dict(zip(parts[1::2], parts[2::2]))


def run_checks(db):
    # Run every check. Return {check name: list of bad rows}
    results = {}
    for name, sql in read_checks().items():
        results[name] = db.execute(sql).fetchall()
    return results


def failed_checks(results):
    # Keep only real failures: bad rows found, and not an info-only check
    return {
        name: rows
        for name, rows in results.items()
        if rows and name not in INFO_ONLY
    }