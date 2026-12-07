# These tests only check that our tools work.
# If they pass, we are ready to build.

import sqlite3

import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors

from cpipe import config


def test_rdkit_can_read_aspirin():
    mol = Chem.MolFromSmiles("CC(=O)OC1=CC=CC=C1C(=O)O")
    assert mol is not None


def test_aspirin_weight_is_correct():
    mol = Chem.MolFromSmiles("CC(=O)OC1=CC=CC=C1C(=O)O")
    weight = Descriptors.MolWt(mol)
    assert round(weight, 2) == 180.16


def test_rdkit_rejects_bad_smiles():
    mol = Chem.MolFromSmiles("not_a_smiles")
    assert mol is None


def test_sqlite_can_save_and_read():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE drugs (name TEXT)")
    db.execute("INSERT INTO drugs VALUES ('aspirin')")
    count = db.execute("SELECT COUNT(*) FROM drugs").fetchone()[0]
    assert count == 1


def test_seed_file_is_ok():
    df = pd.read_csv(config.SEED_CSV)
    assert list(df.columns) == ["cid", "name"]
    assert len(df) == 10
    assert df["cid"].is_unique