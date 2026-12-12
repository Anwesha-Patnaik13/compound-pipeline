import numpy as np

from water_mm import BOND_LENGTH, ANGLE, ANGLE_SPRING

# Morse settings. ALPHA is chosen so that near the equilibrium bond
# length it matches the MM spring: 2 * DEPTH * ALPHA**2 = 45
DEPTH = 5.1     # eV
ALPHA = 2.1     # 1/Angstrom


def water_energy(positions):
    """Energy of one water molecule, Morse bonds. Atom order: O, H, H."""
    o, h1, h2 = positions
    v1 = h1 - o
    v2 = h2 - o
    r1 = np.linalg.norm(v1)
    r2 = np.linalg.norm(v2)
    angle = np.arccos(np.dot(v1, v2) / (r1 * r2))

    bond_energy = 0.0
    for r in (r1, r2):
        bond_energy += DEPTH * (1 - np.exp(-ALPHA * (r - BOND_LENGTH))) ** 2
    angle_energy = 0.5 * ANGLE_SPRING * (angle - ANGLE) ** 2
    return bond_energy + angle_energy