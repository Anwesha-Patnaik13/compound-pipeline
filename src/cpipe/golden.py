# golden.py - export the database to a stable list, for golden-file tests

import json

from cpipe import config

GOLDEN_FILE = config.GOLDEN_DIR / "compounds_golden.json"


def export_rows(db):
    # Every compound with its descriptors, sorted by cid so order never changes
    sql = (
        "SELECT c.cid, c.name, c.smiles, c.formula, c.pubchem_weight, "
        "d.mol_weight, d.logp, d.hbd, d.hba, d.tpsa "
        "FROM compounds c JOIN descriptors d ON c.cid = d.cid "
        "ORDER BY c.cid"
    )
    columns = [
        "cid", "name", "smiles", "formula", "pubchem_weight",
        "mol_weight", "logp", "hbd", "hba", "tpsa",
    ]
    return [dict(zip(columns, row)) for row in db.execute(sql)]


def save_golden(rows):
    GOLDEN_FILE.write_text(json.dumps(rows, indent=2) + "\n")


def load_golden():
    return json.loads(GOLDEN_FILE.read_text())