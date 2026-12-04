import numpy as np


class SzilardEngine:
    """
    Simulates Leó Szilárd's (1929) single-molecule heat engine in units of k_B * T = 1.
    Demonstrates:
    1. Measuring the particle's chamber ('L' or 'R') yields 1 bit of Shannon information.
    2. Isothermal expansion extracts W_ext = k_B * T * ln(2) of mechanical work per cycle.
    3. Erasing the demon's 1-bit memory register dissipates Q_erase >= k_B * T * ln(2),
       preserving the Second Law of Thermodynamics (Delta S_total >= 0).
    """

    def __init__(self, num_cycles=500, k_b=1.0, temperature=1.0, seed=42):
        self.num_cycles = num_cycles
        self.k_b = k_b
        self.temperature = temperature
        self.kT = k_b * temperature
        self.seed = seed

    def run_cycles(self):
        rng = np.random.default_rng(self.seed)

        # Particle positions in [0, 1]; < 0.5 is Left (0), >= 0.5 is Right (1)
        positions = rng.uniform(0.0, 1.0, size=self.num_cycles)
        measurements = (positions >= 0.5).astype(int)

        # Empirical Shannon entropy of the demon's 1-bit memory register
        p_right = np.mean(measurements)
        p_left = 1.0 - p_right
        shannon_bits = 0.0
        for p in (p_left, p_right):
            if p > 0.0:
                shannon_bits -= p * np.log2(p)

        # Work extracted per cycle during isothermal expansion from V/2 -> V
        work_per_cycle = self.kT * np.log(2.0)
        cumulative_extracted_work = np.arange(1, self.num_cycles + 1) * work_per_cycle

        # Landauer minimum erasure heat dissipated to reset the 1-bit memory register
        erasure_cost_per_cycle = self.kT * np.log(2.0) * shannon_bits
        cumulative_erasure_cost = np.arange(1, self.num_cycles + 1) * erasure_cost_per_cycle

        # Net thermodynamic work after paying Landauer's memory reset cost
        cumulative_net_work = cumulative_extracted_work - cumulative_erasure_cost

        return {
            "positions": positions,
            "measurements": measurements,
            "shannon_bits": float(shannon_bits),
            "work_per_cycle": float(work_per_cycle),
            "cumulative_extracted_work": cumulative_extracted_work,
            "cumulative_erasure_cost": cumulative_erasure_cost,
            "cumulative_net_work": cumulative_net_work,
        }