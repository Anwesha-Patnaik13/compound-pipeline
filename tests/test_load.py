# Tests for load.py and the database rules. Uses a throwaway in-memory database.

import sqlite3

import pytest

from cpipe.load import add_compound, connect, create_tables

ASPIRIN = {
    "smiles": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "formula": "C9H8O4",
    "weight": 180.16,
}


@pytest.fixture
def db():
    # A fresh empty database for every test
    database = connect(":memory:")
    create_tables(database)
    return database


def count(db, table):
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_good_compound_loads_into_both_tables(db):
    add_compound(db, 2244, "aspirin", ASPIRIN)
    assert count(db, "compounds") == 1
    assert count(db, "descriptors") == 1


def test_smiles_is_stored_in_standard_form(db):
    add_compound(db, 2244, "aspirin", ASPIRIN)
    smiles = db.execute("SELECT smiles FROM compounds").fetchone()[0]
    assert smiles == "CC(=O)Oc1ccccc1C(=O)O"


def test_duplicate_cid_is_rejected(db):
    add_compound(db, 2244, "aspirin", ASPIRIN)
    with pytest.raises(sqlite3.IntegrityError):
        add_compound(db, 2244, "aspirin", ASPIRIN)


def test_same_molecule_with_new_cid_is_rejected(db):
    add_compound(db, 2244, "aspirin", ASPIRIN)
    with pytest.raises(sqlite3.IntegrityError):
        add_compound(db, 9999, "aspirin copy", ASPIRIN)


def test_blank_name_is_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        add_compound(db, 2244, "   ", ASPIRIN)


def test_bad_smiles_is_rejected(db):
    bad = {"smiles": "not_a_smiles", "formula": "X", "weight": 1.0}
    with pytest.raises(ValueError):
        add_compound(db, 1, "bad", bad)


def test_failed_insert_leaves_nothing_behind(db):
    # Blank name fails on the first insert, so nothing should be saved
    with pytest.raises(sqlite3.IntegrityError):
        add_compound(db, 2244, "", ASPIRIN)
    assert count(db, "compounds") == 0
    assert count(db, "descriptors") == 0


def test_descriptor_without_compound_is_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO descriptors (cid, mol_weight, logp, hbd, hba, tpsa) "
            "VALUES (777, 100.0, 1.0, 1, 1, 10.0)"
        )


def test_negative_weight_is_rejected(db):
    bad = {**ASPIRIN, "weight": -5}
    with pytest.raises(sqlite3.IntegrityError):
        add_compound(db, 2244, "aspirin", bad)