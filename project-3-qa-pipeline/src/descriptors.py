from rdkit import Chem
from rdkit.Chem import Descriptors


def calculate_descriptors(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None

    return {
        "Molecular_Weight": Descriptors.MolWt(mol),
        "Exact_Molecular_Weight": Descriptors.ExactMolWt(mol),
        "LogP": Descriptors.MolLogP(mol),
        "TPSA": Descriptors.TPSA(mol),
        "HBD": Descriptors.NumHDonors(mol),
        "HBA": Descriptors.NumHAcceptors(mol),
        "Rotatable_Bonds": Descriptors.NumRotatableBonds(mol),
        "Ring_Count": Descriptors.RingCount(mol),
        "Heavy_Atom_Count": Descriptors.HeavyAtomCount(mol),
        "Fraction_CSP3": Descriptors.FractionCSP3(mol),
        "QED": Descriptors.qed(mol),
    }