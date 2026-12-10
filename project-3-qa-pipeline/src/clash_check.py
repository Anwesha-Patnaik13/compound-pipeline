from Bio.PDB import NeighborSearch

CLASH_DISTANCE = 2.2  # Angstrom, two atoms closer than this are a clash


def find_clashes(structure):
    atoms = [a for a in structure[0].get_atoms() if a.get_parent().id[0] == " "]
    search = NeighborSearch(atoms)
    clashes = []

    for atom1, atom2 in search.search_all(CLASH_DISTANCE):
        res1 = atom1.get_parent()
        res2 = atom2.get_parent()

        # skip atoms in the same or neighbouring residues (they are bonded)
        same_chain = res1.get_parent() is res2.get_parent()
        if same_chain and abs(res1.id[1] - res2.id[1]) <= 1:
            continue

        # skip disulfide bonds
        if atom1.name == "SG" and atom2.name == "SG":
            continue

        distance = atom1 - atom2
        clashes.append(
            f"{res1.get_resname()}{res1.id[1]} {atom1.name} - "
            f"{res2.get_resname()}{res2.id[1]} {atom2.name}: {distance:.2f} A"
        )

    return clashes