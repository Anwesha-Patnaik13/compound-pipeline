from Bio.PDB import PDBIO, PDBParser

structure = PDBParser(QUIET=True).get_structure("bad", "data/1ubq.pdb")
chain = structure[0]["A"]

# move one atom of residue 10 so it sits right next to residue 40
chain[10]["CA"].coord = chain[40]["CA"].coord + 1.0

io = PDBIO()
io.set_structure(structure)
io.save("data/1ubq_bad.pdb")