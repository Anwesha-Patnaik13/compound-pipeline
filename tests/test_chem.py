# Tests for chem.py

import pytest

from cpipe.chem import calc_descriptors, clean_smiles

ASPIRIN = "CC(=O)OC1=CC=CC=C1C(=O)O"
CAFFEINE = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"


# ---------- clean_smiles ----------

def test_same_molecule_gives_same_text():
    assert clean_smiles("OCC") == clean_smiles("C(O)C") == "CCO"


def test_aspirin_standard_form():
    assert clean_smiles(ASPIRIN) == "CC(=O)Oc1ccccc1C(=O)O"


def test_cleaning_twice_changes_nothing():
    once = clean_smiles(ASPIRIN)
    twice = clean_smiles(once)
    assert once == twice


def test_spaces_are_ignored():
    assert clean_smiles("  CCO  ") == "CCO"


def test_bad_input_returns_none():
    for bad in ["not_a_smiles", "", "   ", None, 123]:
        assert clean_smiles(bad) is None


# ---------- calc_descriptors ----------

def test_aspirin_numbers():
    d = calc_descriptors(ASPIRIN)
    assert d["mol_weight"] == 180.16
    assert d["hbd"] == 1
    assert d["tpsa"] == pytest.approx(63.6, abs=0.1)


def test_descriptors_have_all_five_keys():
    d = calc_descriptors(ASPIRIN)
    assert set(d) == {"mol_weight", "logp", "hbd", "hba", "tpsa"}


def test_descriptors_bad_input_returns_none():
    assert calc_descriptors("not_a_smiles") is None
    assert calc_descriptors(None) is None


# ---------- cross-check: PubChem vs RDKit ----------

def test_pubchem_weight_matches_rdkit_weight():
    # (smiles, weight PubChem sent us)
    pairs = [(ASPIRIN, 180.16), (CAFFEINE, 194.19)]
    for smiles, pubchem_weight in pairs:
        rdkit_weight = calc_descriptors(smiles)["mol_weight"]
        assert rdkit_weight == pytest.approx(pubchem_weight, abs=0.05)