import numpy as np
from ase.calculators.calculator import Calculator, all_changes

# Force field settings for water (units: Angstrom, eV, radians)
BOND_LENGTH = 0.9572
ANGLE = np.radians(104.52)
BOND_SPRING = 45.0
ANGLE_SPRING = 3.5


def water_energy(positions):
    """Energy of one water molecule. Atom order: O, H, H."""
    o, h1, h2 = positions
    v1 = h1 - o
    v2 = h2 - o
    r1 = np.linalg.norm(v1)
    r2 = np.linalg.norm(v2)
    angle = np.arccos(np.dot(v1, v2) / (r1 * r2))

    bond_energy = 0.5 * BOND_SPRING * ((r1 - BOND_LENGTH) ** 2 + (r2 - BOND_LENGTH) ** 2)
    angle_energy = 0.5 * ANGLE_SPRING * (angle - ANGLE) ** 2
    return bond_energy + angle_energy


class WaterMM(Calculator):
    implemented_properties = ["energy", "forces"]

    def calculate(self, atoms=None, properties=["energy"], system_changes=all_changes):
        Calculator.calculate(self, atoms, properties, system_changes)
        positions = self.atoms.get_positions()

        # Forces = minus the slope of the energy, found by tiny nudges
        step = 1e-4
        forces = np.zeros_like(positions)
        for i in range(len(positions)):
            for axis in range(3):
                plus = positions.copy()
                minus = positions.copy()
                plus[i, axis] += step
                minus[i, axis] -= step
                forces[i, axis] = -(water_energy(plus) - water_energy(minus)) / (2 * step)

        self.results["energy"] = water_energy(positions)
        self.results["forces"] = forces