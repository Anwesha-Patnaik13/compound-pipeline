# Golden-file tests: compare fresh results against the approved saved copy.
# These tests rebuild the data from saved SMILES, so no internet is needed.

import pytest

from cpipe.golden import export_rows, load_golden
from cpipe.load import add_compound, connect, create_tables


def build_db_from_golden():
    # Rebuild a database from the SMILES, formula and weight in the golden file
    db = connect(":memory:")
    create_tables(db)
    for row in load_golden():
        compound = {
            "smiles": row["smiles"],
            "formula": row["formula"],
            "weight": row["pubchem_weight"],
        }
        add_compound(db, row["cid"], row["name"], compound)
    return db


def test_golden_file_has_ten_compounds():
    assert len(load_golden()) == 10


def test_rebuilt_data_matches_golden_exactly():
    fresh = export_rows(build_db_from_golden())
    assert fresh == load_golden()


def test_every_descriptor_matches_golden():
    # Same check, but the failure message names the exact compound and field
    fresh = export_rows(build_db_from_golden())
    for new, old in zip(fresh, load_golden()):
        for field in ("mol_weight", "logp", "hbd", "hba", "tpsa"):
            assert new[field] == pytest.approx(old[field], abs=0.01), (
                f"{old['name']}: {field} was {old[field]}, now {new[field]}"
            )