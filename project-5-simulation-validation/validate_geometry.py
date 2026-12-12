from ase.build import molecule
from ase.optimize import BFGS

from water_mm import WaterMM
from checks import check_value

# Reference values and tolerances
REFERENCE_ENERGY = 0.0      # eV
REFERENCE_BOND = 0.9572     # Angstrom
REFERENCE_ANGLE = 104.52    # degrees

ENERGY_TOLERANCE = 1e-4     # eV
BOND_TOLERANCE = 0.001      # Angstrom
ANGLE_TOLERANCE = 0.1       # degrees


def validate_geometry(reference_energy=REFERENCE_ENERGY):
    """Optimize water and compare against the references. Returns a list of results."""
    water = molecule("H2O")
    water.calc = WaterMM()
    BFGS(water, logfile=None).run(fmax=0.001)

    return [
        check_value("water energy (eV)", water.get_potential_energy(), reference_energy, ENERGY_TOLERANCE),
        check_value("water O-H bond (A)", water.get_distance(0, 1), REFERENCE_BOND, BOND_TOLERANCE),
        check_value("water H-O-H angle (deg)", water.get_angle(1, 0, 2), REFERENCE_ANGLE, ANGLE_TOLERANCE),
    ]


if __name__ == "__main__":
    for result in validate_geometry():
        status = "PASS" if result["passed"] else "FAIL"
        print(status, result["name"], "value", round(result["value"], 5),
              "reference", result["reference"], "tolerance", result["tolerance"])

    print()
    print("Deliberately broken reference (energy should be 5.0, so this must FAIL):")
    for result in validate_geometry(reference_energy=5.0)[:1]:
        status = "PASS" if result["passed"] else "FAIL"
        print(status, result["name"], "value", round(result["value"], 5),
              "reference", result["reference"], "tolerance", result["tolerance"])