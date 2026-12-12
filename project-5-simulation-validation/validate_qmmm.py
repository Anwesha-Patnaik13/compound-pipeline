from ase.build import molecule

from water_mm import water_energy as mm_energy
from water_qm import water_energy as qm_energy
from checks import check_value

QMMM_TOLERANCE = 0.02   # eV


def make_water(shift_x):
    """A slightly stretched water molecule, moved sideways by shift_x."""
    water = molecule("H2O")
    water.set_distance(0, 1, 1.0, fix=0)
    water.set_distance(0, 2, 1.0, fix=0)
    positions = water.get_positions()
    positions[:, 0] += shift_x
    return positions


def validate_qmmm(baseline_offset=0.0):
    """Compare the QM/MM energy with pure MM and pure QM baselines."""
    water_a = make_water(0.0)   # QM region
    water_b = make_water(5.0)   # MM region

    qmmm = qm_energy(water_a) + mm_energy(water_b)
    pure_mm = mm_energy(water_a) + mm_energy(water_b) + baseline_offset
    pure_qm = qm_energy(water_a) + qm_energy(water_b) + baseline_offset

    return [
        check_value("QM/MM vs pure MM energy (eV)", qmmm, pure_mm, QMMM_TOLERANCE),
        check_value("QM/MM vs pure QM energy (eV)", qmmm, pure_qm, QMMM_TOLERANCE),
    ]


if __name__ == "__main__":
    for result in validate_qmmm():
        status = "PASS" if result["passed"] else "FAIL"
        print(status, result["name"], "value", round(result["value"], 5),
              "reference", round(result["reference"], 5), "tolerance", result["tolerance"])

    print()
    print("Deliberately broken baseline (offset by 0.5 eV, so both must FAIL):")
    for result in validate_qmmm(baseline_offset=0.5):
        status = "PASS" if result["passed"] else "FAIL"
        print(status, result["name"], "value", round(result["value"], 5),
              "reference", round(result["reference"], 5), "tolerance", result["tolerance"])