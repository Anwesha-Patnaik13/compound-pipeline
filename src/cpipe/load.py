# load.py - put cleaned compounds into the SQLite database

import sqlite3
from pathlib import Path

import pandas as pd

from cpipe import config
from cpipe.chem import calc_descriptors, clean_smiles
from cpipe.fetch import get_compound

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def connect(db_path=None):
    # Foreign keys must be switched on for every new connection.
    db = sqlite3.connect(db_path or config.DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def create_tables(db):
    db.executescript(SCHEMA_FILE.read_text())


def add_compound(db, cid, name, compound):
    # Save one compound and its descriptors. No internet needed here.
    smiles = clean_smiles(compound["smiles"])
    if smiles is None:
        raise ValueError(f"CID {cid}: bad SMILES")

    d = calc_descriptors(smiles)

    # "with db" saves both rows together, or neither if something fails
    with db:
        db.execute(
            "INSERT INTO compounds (cid, name, smiles, formula, pubchem_weight) "
            "VALUES (?, ?, ?, ?, ?)",
            (cid, name, smiles, compound["formula"], compound["weight"]),
        )
        db.execute(
            "INSERT INTO descriptors (cid, mol_weight, logp, hbd, hba, tpsa) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (cid, d["mol_weight"], d["logp"], d["hbd"], d["hba"], d["tpsa"]),
        )


def load_csv(db, csv_path=None):
    # Read a CSV, fetch each compound, save it. Bad rows are skipped, not fatal.
    df = pd.read_csv(csv_path or config.SEED_CSV, dtype=str)
    loaded = 0
    skipped = []

    for _, row in df.iterrows():
        try:
            cid = int(row["cid"])
            compound = get_compound(cid)
            add_compound(db, cid, row["name"], compound)
            loaded += 1
        except Exception as error:
            skipped.append((row["cid"], str(error)))

    return {"loaded": loaded, "skipped": skipped}