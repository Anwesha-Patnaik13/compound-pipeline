import csv
import math

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

from descriptors import calculate_descriptors
from molecular_weight import molecular_weight

MW_TOLERANCE = 0.05  # g/mol, RDKit and the formula calculator must agree


def find_chem_problems(csv_path):
    with open(csv_path, newline="") as f:
        rows = list(csv.DictReader(f))

    problems = []
    for row in rows:
        name, smiles = row["name"], row["smiles"]

        values = calculate_descriptors(smiles)
        if values is None:
            problems.append(f"{name}: invalid SMILES {smiles}")
            continue

        for key, value in values.items():
            if not math.isfinite(value):
                problems.append(f"{name}: {key} is not a finite number")

        # cross-check RDKit against the formula-based calculator
        formula = rdMolDescriptors.CalcMolFormula(Chem.MolFromSmiles(smiles))
        try:
            formula_mw = molecular_weight(formula)
        except ValueError as error:
            problems.append(f"{name}: formula {formula} could not be checked ({error})")
            continue

        difference = abs(formula_mw - values["Molecular_Weight"])
        if difference > MW_TOLERANCE:
            problems.append(f"{name}: molecular weight differs by {difference:.3f}")

    return problems, len(rows)