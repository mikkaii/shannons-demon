import numpy as np


class ShannonsDemonSimulator:
    """
    Demonstrates Volatility Harvesting (Shannon's Demon) as a financial thermal ratchet:
    - Underlying risky asset S_t has zero expected log-drift (median return = 0%),
      oscillating symmetrically around its starting price.
    - Buy-and-Hold (100% asset) experiences zero median growth.
    - Shannon's Demon (50% asset / 50% zero-interest cash, rebalanced every step)
      sells high after upward fluctuations and buys low after downward fluctuations,
      ratcheting symmetric volatility into strictly positive compound return.
    """

    def __init__(self, target_weight=0.5, cash_return=0.0):
        self.target_weight = target_weight
        self.cash_return = cash_return

    def simulate_binary_lattice(self, steps=60, up_mult=2.0, down_mult=0.5):
        """
        Exact alternating u=2.0 (+100%), d=0.5 (-50%) lattice from Shannon's MIT lecture.
        Asset returns to 1.0 every 2 steps, while the 50/50 rebalanced portfolio grows by 1.125x.
        """
        asset_wealth = np.ones(steps + 1, dtype=np.float64)
        demon_wealth = np.ones(steps + 1, dtype=np.float64)

        w = self.target_weight
        for t in range(steps):
            mult = up_mult if (t % 2 == 0) else down_mult
            asset_wealth[t + 1] = asset_wealth[t] * mult
            port_mult = w * mult + (1.0 - w) * (1.0 + self.cash_return)
            demon_wealth[t + 1] = demon_wealth[t] * port_mult

        return asset_wealth, demon_wealth

    def simulate_zero_drift_gbm(self, steps=252, num_paths=1000, step_vol=0.35, seed=42):
        """
        Simulates zero-log-drift symmetric random walks:
        log(S_{t+1} / S_t) = sigma * Z_t,  Z_t ~ N(0, 1)
        Here E[log(S_T / S_0)] = 0 (zero median return for Buy-and-Hold),
        while Shannon's Demon achieves theoretical log-growth g ≈ 0.5 * w * (1 - w) * sigma^2.
        """
        rng = np.random.default_rng(seed)
        shocks = rng.normal(0.0, step_vol, size=(num_paths, steps))
        asset_multipliers = np.exp(shocks)

        asset_paths = np.ones((num_paths, steps + 1), dtype=np.float64)
        demon_paths = np.ones((num_paths, steps + 1), dtype=np.float64)
        cumulative_harvested_cash = np.zeros((num_paths, steps + 1), dtype=np.float64)

        w = self.target_weight
        for t in range(steps):
            m = asset_multipliers[:, t]
            asset_paths[:, t + 1] = asset_paths[:, t] * m

            # Pre-rebalance values of risky sleeve and cash sleeve
            risky_val = w * demon_paths[:, t] * m
            cash_val = (1.0 - w) * demon_paths[:, t] * (1.0 + self.cash_return)
            total_val = risky_val + cash_val
            demon_paths[:, t + 1] = total_val

            # Rebalance trade: positive means selling high into cash; negative means buying low
            target_risky = w * total_val
            trade_to_cash = risky_val - target_risky
            cumulative_harvested_cash[:, t + 1] = cumulative_harvested_cash[:, t] + trade_to_cash

        theoretical_log_growth = 0.5 * w * (1.0 - w) * (step_vol ** 2)
        empirical_log_growth = np.mean(np.log(demon_paths[:, -1])) / steps

        return {
            "asset_paths": asset_paths,
            "demon_paths": demon_paths,
            "cumulative_harvested_cash": cumulative_harvested_cash,
            "theoretical_log_growth": float(theoretical_log_growth),
            "empirical_log_growth": float(empirical_log_growth),
        }