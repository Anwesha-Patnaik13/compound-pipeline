# ideal backbone bond lengths in Angstrom
BACKBONE_BONDS = [("N", "CA", 1.458), ("CA", "C", 1.525), ("C", "O", 1.231)]
PEPTIDE_BOND = 1.329  # C of one residue to N of the next
TOLERANCE = 0.10


def check_bond(label, atom1, atom2, ideal, errors):
    length = atom1 - atom2
    if abs(length - ideal) > TOLERANCE:
        errors.append(f"{label}: {length:.2f} A (ideal {ideal:.2f} A)")


def find_bond_errors(structure):
    residues = [r for r in structure[0].get_residues() if r.id[0] == " "]
    errors = []

    for i, res in enumerate(residues):
        name = f"{res.get_resname()}{res.id[1]}"

        for atom_a, atom_b, ideal in BACKBONE_BONDS:
            if atom_a in res and atom_b in res:
                check_bond(f"{name} {atom_a}-{atom_b}", res[atom_a], res[atom_b], ideal, errors)

        # peptide bond to the next residue
        if i + 1 < len(residues):
            nxt = residues[i + 1]
            same_chain = res.get_parent() is nxt.get_parent()
            if same_chain and nxt.id[1] == res.id[1] + 1 and "C" in res and "N" in nxt:
                check_bond(f"{name} C - {nxt.get_resname()}{nxt.id[1]} N", res["C"], nxt["N"], PEPTIDE_BOND, errors)

    return errors