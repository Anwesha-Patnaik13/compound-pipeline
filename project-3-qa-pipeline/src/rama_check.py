import math

import numpy as np


def is_allowed(phi, psi):
    # simplified allowed regions, in degrees
    if -180 <= phi <= -30 and -100 <= psi <= 60:  # alpha helix and bridge
        return True
    if -180 <= phi <= -40 and (psi >= 80 or psi <= -170):  # beta sheet
        return True
    if 30 <= phi <= 100 and -20 <= psi <= 90:  # left-handed helix
        return True
    return False


def dihedral(p0, p1, p2, p3):
    # torsion angle in degrees from four points
    b0 = p0 - p1
    b1 = p2 - p1
    b2 = p3 - p2
    b1 = b1 / math.sqrt(np.dot(b1, b1))

    v = b0 - np.dot(b0, b1) * b1
    w = b2 - np.dot(b2, b1) * b1
    x = np.dot(v, w)
    y = np.dot(np.cross(b1, v), w)
    return math.degrees(math.atan2(y, x))


def find_rama_outliers(structure):
    residues = [r for r in structure[0].get_residues() if r.id[0] == " "]
    outliers = []

    for i in range(1, len(residues) - 1):
        prev_res, res, next_res = residues[i - 1], residues[i], residues[i + 1]

        if res.get_resname() == "GLY":  # glycine is allowed almost anywhere
            continue

        # skip if the residues are not consecutive or atoms are missing
        if prev_res.id[1] + 1 != res.id[1] or res.id[1] + 1 != next_res.id[1]:
            continue
        if "C" not in prev_res or "N" not in next_res:
            continue
        if "N" not in res or "CA" not in res or "C" not in res:
            continue

        phi = dihedral(prev_res["C"].coord, res["N"].coord, res["CA"].coord, res["C"].coord)
        psi = dihedral(res["N"].coord, res["CA"].coord, res["C"].coord, next_res["N"].coord)

        if not is_allowed(phi, psi):
            outliers.append(f"{res.get_resname()}{res.id[1]}: phi {phi:.0f}, psi {psi:.0f}")

    return outliers