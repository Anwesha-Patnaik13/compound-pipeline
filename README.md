# Compound Data Pipeline with SQL Validation

A small QA-focused pipeline: **PubChem -> RDKit -> SQLite -> SQL validation -> golden-file tests.**
It shows how to test scientific data at every stage, not just the code.

## What it does

1. **Fetch** compounds from the PubChem API, with caching, retries and rate-limit politeness.
2. **Clean** structures with RDKit (canonical SMILES) and calculate descriptors.
3. **Store** results in SQLite, with constraints that reject bad data.
4. **Validate** stored data with SQL audit queries.
5. **Guard** against silent changes with golden-file regression tests.

## QA techniques used

| Technique | Where |
|---|---|
| Mocked HTTP (no live API in tests) | `tests/test_fetch.py` |
| Retry only on temporary errors (503), never on 400 | `fetch.py` |
| Idempotence (cleaning twice changes nothing) | `tests/test_chem.py` |
| Cross-check of two sources (PubChem vs RDKit weight) | `validate.sql` |
| Database constraints and transaction rollback | `schema.sql`, `tests/test_load.py` |
| Negative testing (planted bad data must be caught) | `tests/test_validate.py` |
| Golden-file regression with readable failure messages | `tests/test_golden.py` |

## SQL validation checks

Each check returns the bad rows, so zero rows means pass.

- `weight_mismatch`: PubChem and RDKit weights differ by more than 0.1
- `missing_descriptors`: compound with no descriptor row
- `orphan_descriptors`: descriptor row with no compound
- `empty_formula`: blank formula
- `lipinski_flag`: informational only

## Setup

```
conda create -n cpipe python=3.11 -y
conda activate cpipe
conda install -c conda-forge rdkit -y
pip install -e ".[dev]"
```

## Run the tests

```
pytest
```

The tests need no internet. Only building the real database from PubChem does.

## Build the database

```
python -c "from cpipe.load import connect, create_tables, load_csv; db = connect(); create_tables(db); print(load_csv(db))"
```

## A real bug found while building this

My first full load hit PubChem's rate limit: 8 of 10 requests returned `503 ServerBusy`. The loader reported the skipped rows instead of hiding them. I then added throttling and made the loader resume from the cache.

## Project layout

```
src/cpipe/    fetch.py, chem.py, load.py, validate.py, golden.py, schema.sql, validate.sql
tests/        unit, database, validation and golden-file tests
data/         seed_compounds.csv, bad_compounds.csv
```