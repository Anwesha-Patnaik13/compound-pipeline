# Tests for validate.py. Each check must catch the bad data we plant.

import pytest

from cpipe.load import add_compound, connect, create_tables
from cpipe.validate import failed_checks, read_checks, run_checks

ASPIRIN = {
    "smiles": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "formula": "C9H8O4",
    "weight": 180.16,
}
ATORVASTATIN = {
    "smiles": "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)c(-c2ccc(F)cc2)n1CC[C@@H](O)C[C@@H](O)CC(=O)O",
    "formula": "C33H35FN2O5",
    "weight": 558.6,
}


@pytest.fixture
def db():
    database = connect(":memory:")
    create_tables(database)
    return database


def test_all_five_checks_are_found():
    names = set(read_checks())
    assert names == {
        "weight_mismatch",
        "missing_descriptors",
        "orphan_descriptors",
        "empty_formula",
        "lipinski_flag",
    }


def test_clean_data_has_no_failures(db):
    add_compound(db, 2244, "aspirin", ASPIRIN)
    assert failed_checks(run_checks(db)) == {}


def test_wrong_pubchem_weight_is_caught(db):
    wrong = {**ASPIRIN, "weight": 190.0}  # 10 off from the real 180.16
    add_compound(db, 2244, "aspirin", wrong)
    assert "weight_mismatch" in failed_checks(run_checks(db))


def test_missing_descriptors_is_caught(db):
    db.execute(
        "INSERT INTO compounds (cid, name, smiles, formula, pubchem_weight) "
        "VALUES (1, 'lonely', 'CCO', 'C2H6O', 46.07)"
    )
    assert "missing_descriptors" in failed_checks(run_checks(db))


def test_orphan_descriptors_is_caught(db):
    # Foreign keys block this, so switch them off to sneak bad data in
    db.execute("PRAGMA foreign_keys = OFF")
    db.execute(
        "INSERT INTO descriptors (cid, mol_weight, logp, hbd, hba, tpsa) "
        "VALUES (777, 100.0, 1.0, 1, 1, 10.0)"
    )
    assert "orphan_descriptors" in failed_checks(run_checks(db))


def test_empty_formula_is_caught(db):
    add_compound(db, 2244, "aspirin", {**ASPIRIN, "formula": "   "})
    assert "empty_formula" in failed_checks(run_checks(db))


def test_lipinski_flag_finds_atorvastatin_but_is_not_a_failure(db):
    add_compound(db, 60823, "atorvastatin", ATORVASTATIN)
    results = run_checks(db)
    assert len(results["lipinski_flag"]) == 1
    assert failed_checks(results) == {}