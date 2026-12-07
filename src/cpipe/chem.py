# chem.py - clean up chemistry data with RDKit

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors


def clean_smiles(smiles):
    # Return the standard (canonical) SMILES, or None if the input is bad.

    # 1. Reject empty or non-text input
    if not isinstance(smiles, str) or smiles.strip() == "":
        return None

    # 2. Ask RDKit to read it
    mol = Chem.MolFromSmiles(smiles.strip())

    # 3. RDKit gives back None when it can't read the text
    if mol is None:
        return None

    # 4. Write it back out in the standard form
    return Chem.MolToSmiles(mol)


def calc_descriptors(smiles):
    # Return a dictionary of numbers describing the molecule, or None if bad.

    # 1. Read the molecule
    mol = Chem.MolFromSmiles(smiles) if isinstance(smiles, str) else None
    if mol is None:
        return None

    # 2. Calculate the numbers (rounded so results are stable)
    return {
        "mol_weight": round(Descriptors.MolWt(mol), 2),
        "logp": round(Crippen.MolLogP(mol), 2),
        "hbd": Lipinski.NumHDonors(mol),
        "hba": Lipinski.NumHAcceptors(mol),
        "tpsa": round(rdMolDescriptors.CalcTPSA(mol), 2),
    }