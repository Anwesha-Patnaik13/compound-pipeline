from Bio.PDB import PDBParser

parser = PDBParser(QUIET=True)
structure = parser.get_structure("1ubq", "data/1ubq.pdb")

residues = [r for r in structure.get_residues() if r.id[0] == " "]
atoms = list(structure.get_atoms())

print("Residues:", len(residues))
print("Atoms:", len(atoms))