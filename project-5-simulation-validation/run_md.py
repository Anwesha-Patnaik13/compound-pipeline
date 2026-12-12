import os
import numpy as np
from ase import units
from ase.build import molecule
from ase.io import Trajectory
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase.md.verlet import VelocityVerlet

from water_mm import WaterMM

TARGET_TEMPERATURE = 300   # Kelvin
TIME_STEP = 0.5            # femtoseconds
N_STEPS = 1000
WRITE_INTERVAL = 10        # write every 10 steps


def run_md(output_folder="reports", seed=42):
    """Run a short NVE simulation of water. Returns the paths of the two output files."""
    os.makedirs(output_folder, exist_ok=True)
    log_path = os.path.join(output_folder, "md_log.csv")
    traj_path = os.path.join(output_folder, "md.traj")

    water = molecule("H2O")
    water.calc = WaterMM()
    MaxwellBoltzmannDistribution(water, temperature_K=TARGET_TEMPERATURE,
                                 rng=np.random.default_rng(seed))

    dyn = VelocityVerlet(water, timestep=TIME_STEP * units.fs)

    with open(log_path, "w") as log_file:
        log_file.write("step,time_fs,potential_eV,kinetic_eV,total_eV,temperature_K\n")

        def write_log_row():
            step = dyn.get_number_of_steps()
            potential = water.get_potential_energy()
            kinetic = water.get_kinetic_energy()
            temperature = water.get_temperature()
            log_file.write(f"{step},{step * TIME_STEP},{potential},{kinetic},"
                           f"{potential + kinetic},{temperature}\n")

        trajectory = Trajectory(traj_path, "w", water)
        dyn.attach(write_log_row, interval=WRITE_INTERVAL)
        dyn.attach(trajectory.write, interval=WRITE_INTERVAL)
        dyn.run(N_STEPS)
        trajectory.close()

    return log_path, traj_path


if __name__ == "__main__":
    log_path, traj_path = run_md()
    print("Log file:", log_path)
    print("Trajectory file:", traj_path)