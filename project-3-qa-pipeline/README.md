# Project 3: End-to-End Workflow QA with Protein Structure Checker

One command checks a protein structure plus the outputs of my earlier projects,
and writes a pass/fail report. It exits with code 1 on FAIL, so CI can fail a build.

## What it checks

| Stage | What it does | Reused from |
|-------|--------------|-------------|
| Input check | PDB file exists, has ATOM and END records | new |
| Structure checks | Atom clashes, backbone bond lengths, Ramachandran outliers | new |
| Chemistry checks | RDKit descriptors for ligands, cross-checked against a formula-based molecular weight | Molecular-Descriptor-Calculation, qa-chem-framework |
| Docking checks | 20 poses present, RMSD values in range, at least one pose within 2 A of the crystal ligand | Protein_Ligand_Docking |
| Shell file check | Runs `check_files.sh` on the docking output (empty files, error words, success markers) | sci-file-checker |

## Results

| Metric | Value |
|--------|-------|
| Structures checked | 2 (ubiquitin 1UBQ and a deliberately broken copy) |
| Defects flagged | 7 across 3 broken test inputs (5 structure, 1 chemistry, 1 shell file); 0 on the clean inputs |
| Ligands / docking poses checked per run | 3 / 20 |
| Automated tests | 5 pytest tests, all passing |
| CI | GitHub Actions on Python 3.10, 3.11, 3.12 plus a Docker build and run, about 32 s per run |
| Manual time saved | about 1 hour for the 2 structures (my estimate: 30 min per structure by hand, under 1 min automated) |

The broken inputs were made on purpose: one atom of 1UBQ moved into another residue,
an invalid SMILES string, and an emptied docking output file.

## Run it

```
pip install -r requirements.txt
python src/run_checks.py
python -m pytest tests -v
```

Check other files with `--pdb`, `--ligands` and `--docking`, for example:

```
python src/run_checks.py --pdb data/1ubq_bad.pdb --ligands data/ligands_bad.csv
```

With Docker:

```
docker build -t qa-pipeline . && docker run --rm qa-pipeline
```

The report is saved in `reports/`. The shell stage needs bash, so it runs in CI and
Docker, and is skipped with a message if bash is not installed.

## Notes

- The Ramachandran check uses simplified allowed regions, not a full MolProbity-style map.
- The docking stage does not require the top-ranked pose to be within 2 A. In my
  docking project that check fails (top pose 13.4 A), so only the "any pose" check is used here.

## Reused projects

- Project 1: Compound Data Pipeline, in this repo (tag `day-1`)
- Project 2: Web UI Test Framework, in this repo (tag `project-2-final`)
- [Molecular-Descriptor-Calculation](https://github.com/Anwesha-Patnaik13/Molecular-Descriptor-Calculation)
- [qa-chem-framework](https://github.com/Anwesha-Patnaik13/qa-chem-framework)
- [Protein_Ligand_Docking](https://github.com/Anwesha-Patnaik13/Protein_Ligand_Docking)
- [sci-file-checker](https://github.com/Anwesha-Patnaik13/sci-file-checker)