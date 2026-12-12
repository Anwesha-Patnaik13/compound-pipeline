from ase.build import molecule
from ase.optimize import BFGS

from water_mm import WaterMM

water = molecule("H2O")
water.calc = WaterMM()

print("Before: energy", water.get_potential_energy())
print("Before: O-H bond", water.get_distance(0, 1), "angle", water.get_angle(1, 0, 2))

BFGS(water, logfile=None).run(fmax=0.001)

print("After: energy", water.get_potential_energy())
print("After: O-H bond", water.get_distance(0, 1), "angle", water.get_angle(1, 0, 2))