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

## Day 2: Selenium UI tests

Browser tests for [saucedemo.com](https://www.saucedemo.com) using Selenium and pytest.

**What it shows**

| Technique | Where |
|---|---|
| Page Object Model (one class per page) | `ui_tests/pages/` |
| Pytest fixture for browser setup and cleanup | `ui_tests/conftest.py` |
| Explicit waits instead of fixed sleeps | `ui_tests/pages/` |
| Screenshot saved automatically on failure | `ui_tests/conftest.py` |
| Headless mode for Docker and CI | `HEADLESS=1` |
| Docker image with Chrome and the tests | `Dockerfile` |
| GitHub Actions runs the tests on every push | `.github/workflows/ui-tests.yml` |

**Run locally**

    pip install -r requirements-ui.txt
    pytest ui_tests -v

**Run headless (no browser window)**

    $env:HEADLESS = "1"      # PowerShell
    pytest ui_tests -v

**Run in Docker**

    docker build -t ui-tests .
    docker run --rm ui-tests

Failure screenshots are saved to `screenshots/`. In GitHub Actions they are uploaded as a downloadable artifact.

## Project 2 results

| Metric | Result |
|---|---|
| Test cases | 3 per run |
| Pass rate | 100% (3 of 3) |
| Run time | about 1m 24s for the full CI run |
| Python versions tested | 3.10, 3.11, 3.12 |
| Reports | HTML report uploaded as a CI artifact for each Python version and for Docker |

**Run it with one Docker command**

    docker build -t ui-tests . && docker run --rm ui-tests

**How CI works**

Every push runs the tests on Python 3.10, 3.11 and 3.12, and builds and runs the Docker image. Each job saves an HTML report. If a test fails, a screenshot is saved as well.

## Five projects in five days

Each project is in its own folder, with its own requirements, tests, Dockerfile where needed, and GitHub Actions workflow. Each was tagged after CI turned green.

| # | Project | Folder | Tag |
|---|---|---|---|
| 1 | Compound data pipeline (PubChem, RDKit, SQLite, SQL validation, golden-file tests) | `src/cpipe`, `tests`, `data` | `day-1` |
| 2 | Selenium UI test framework | `ui_tests` | `project-2-final` |
| 3 | Protein structure QA pipeline | `project-3-qa-pipeline` | `project-3-final` |
| 4 | Qt GUI test automation | `project-4-gui-testing` | `project-4-final` |
| 5 | Simulation validation suite (force fields, MD, QM/MM) | `project-5-simulation-validation` | `project-5-final` |

### Project 5 at a glance

- Systems validated: 3 (water geometry optimization, NVE MD run, QM/MM water pair)
- Checks run: 12, with 0 failures in the real checks
- Deliberate failures caught: 3 of 3
- Tolerances: 1e-4 eV energy, 0.001 A bond, 0.1 deg angle, 0.005 eV MD energy drift, 100 K average temperature, 0.02 eV QM/MM
- Limits: the QM model is a stand-in (Morse bonds), and the QM/MM pair is uncoupled. See the project README.

See each project folder's README for its own results.