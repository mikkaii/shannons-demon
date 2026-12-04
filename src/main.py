import os
import numpy as np
import matplotlib.pyplot as plt

from szilard_engine import SzilardEngine
from shannon_demon import ShannonsDemonSimulator


def save_combined_plots(szilard_res, lattice_res, gbm_res, out_path="results/szilard_and_shannon_demon.png"):
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle(
        "From Maxwell & Szilárd's Demon to Shannon's Volatility Harvesting",
        fontsize=14,
        fontweight="bold",
    )

    # 1. Szilárd Engine: Work Extracted vs Landauer Memory Erasure Cost
    cycles = np.arange(1, len(szilard_res["cumulative_extracted_work"]) + 1)
    axes[0, 0].plot(
        cycles,
        szilard_res["cumulative_extracted_work"],
        label=r"Isothermal Work Extracted ($N \cdot k_B T \ln 2$)",
        color="#2563eb",
        linewidth=2,
    )
    axes[0, 0].plot(
        cycles,
        szilard_res["cumulative_erasure_cost"],
        "--",
        label=r"Landauer Memory Erasure ($N \cdot k_B T \ln 2 \cdot H$)",
        color="#dc2626",
        linewidth=2,
    )
    axes[0, 0].plot(
        cycles,
        szilard_res["cumulative_net_work"],
        label="Net Closed-Cycle Work (≤ 0)",
        color="#475569",
        linewidth=1.5,
    )
    axes[0, 0].set_title("1. Szilárd 1-Bit Engine: Information-to-Work Accounting")
    axes[0, 0].set_xlabel("Thermodynamic Cycle")
    axes[0, 0].set_ylabel(r"Cumulative Energy ($k_B T$ units)")
    axes[0, 0].legend(loc="upper left", fontsize=8.5)
    axes[0, 0].grid(alpha=0.25)

    # 2. Classic Binary Lattice (u = 2.0, d = 0.5): Exact Ratcheting
    asset_lat, demon_lat = lattice_res
    steps_lat = np.arange(len(asset_lat))
    axes[0, 1].plot(
        steps_lat,
        asset_lat,
        label="Buy-and-Hold Asset (Oscillates 1.0 ↔ 2.0)",
        color="#94a3b8",
        linewidth=1.8,
    )
    axes[0, 1].plot(
        steps_lat,
        demon_lat,
        label=r"Shannon's Demon 50/50 ($1.125^{t/2}$ Growth)",
        color="#16a34a",
        linewidth=2.2,
    )
    axes[0, 1].set_yscale("log")
    axes[0, 1].set_title("2. Discrete Volatility Lattice (Zero Net Asset Drift)")
    axes[0, 1].set_xlabel("Rebalancing Step")
    axes[0, 1].set_ylabel("Portfolio Wealth (Log Scale)")
    axes[0, 1].legend(loc="upper left", fontsize=8.5)
    axes[0, 1].grid(alpha=0.25)

    # 3. Synthetic Zero-Drift GBM: Median & Sample Paths
    asset_paths = gbm_res["asset_paths"]
    demon_paths = gbm_res["demon_paths"]
    t_axis = np.arange(asset_paths.shape[1])

    axes[1, 0].plot(t_axis, asset_paths[0], color="#cbd5e1", alpha=0.8, linewidth=1.0, label="Sample Asset Path")
    axes[1, 0].plot(
        t_axis,
        np.median(asset_paths, axis=0),
        color="#64748b",
        linestyle="--",
        linewidth=2.0,
        label="Median Buy-and-Hold Asset (0% Drift)",
    )
    axes[1, 0].plot(t_axis, demon_paths[0], color="#86efac", alpha=0.9, linewidth=1.2, label="Sample Demon Path")
    axes[1, 0].plot(
        t_axis,
        np.median(demon_paths, axis=0),
        color="#15803d",
        linewidth=2.4,
        label="Median Shannon's Demon (50/50 Rebalanced)",
    )
    axes[1, 0].set_title("3. Synthetic Zero-Drift Asset vs. Volatility Harvesting (1,000 Paths)")
    axes[1, 0].set_xlabel("Time Step")
    axes[1, 0].set_ylabel("Wealth Multiplier")
    axes[1, 0].legend(loc="upper left", fontsize=8.5)
    axes[1, 0].grid(alpha=0.25)

    # 4. Terminal Wealth Distribution (Buy-and-Hold vs Shannon's Demon)
    final_asset = np.log10(asset_paths[:, -1])
    final_demon = np.log10(demon_paths[:, -1])
    axes[1, 1].hist(final_asset, bins=35, alpha=0.55, color="#64748b", label="Buy-and-Hold (Centered at 10^0 = 1.0)")
    axes[1, 1].hist(final_demon, bins=35, alpha=0.65, color="#16a34a", label="Shannon's Demon (Shifted Right > 1.0)")
    axes[1, 1].axvline(0.0, color="black", linestyle="--", linewidth=1.2, label="Break-Even Wealth (1.0x)")
    axes[1, 1].set_title("4. Terminal Log10 Wealth Distribution (T = 252)")
    axes[1, 1].set_xlabel(r"$\log_{10}(W_T / W_0)$")
    axes[1, 1].set_ylabel("Number of Simulated Paths")
    axes[1, 1].legend(loc="upper left", fontsize=8.5)
    axes[1, 1].grid(alpha=0.25)

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main():
    os.makedirs("results", exist_ok=True)

    # 1. Run Szilard Engine Simulation
    engine = SzilardEngine(num_cycles=500, k_b=1.0, temperature=1.0, seed=42)
    szilard_res = engine.run_cycles()

    print("=== 1. SZILARD SINGLE-MOLECULE ENGINE (500 CYCLES) ===")
    print(f"Empirical Memory Entropy H : {szilard_res['shannon_bits']:.4f} bits (ideal = 1.0000 bit)")
    print(f"Work Extracted per Cycle   : {szilard_res['work_per_cycle']:.4f} k_B*T (ln 2)")
    print(f"Total Isothermal Work      : {szilard_res['cumulative_extracted_work'][-1]:.2f} k_B*T")
    print(f"Total Landauer Erasure     : {szilard_res['cumulative_erasure_cost'][-1]:.2f} k_B*T")
    print(f"Net Closed-Cycle Work      : {szilard_res['cumulative_net_work'][-1]:.4f} k_B*T (Second Law intact)\n")

    # 2. Run Shannon's Demon on Exact Binary Lattice (u = 2.0, d = 0.5)
    demon = ShannonsDemonSimulator(target_weight=0.5, cash_return=0.0)
    asset_lat, demon_lat = demon.simulate_binary_lattice(steps=40, up_mult=2.0, down_mult=0.5)

    print("=== 2. SHANNON'S DEMON: EXACT BINARY LATTICE (u=2.0, d=0.5, 40 STEPS) ===")
    print(f"Buy-and-Hold Final Wealth  : {asset_lat[-1]:.4f}x (0.00% net return)")
    print(f"Shannon's Demon Wealth     : {demon_lat[-1]:.4f}x (1.125^20 = {1.125**20:.4f}x)\n")

    # 3. Run Shannon's Demon on Zero-Drift Synthetic Random Walk
    gbm_res = demon.simulate_zero_drift_gbm(steps=252, num_paths=1000, step_vol=0.35, seed=42)
    median_asset = float(np.median(gbm_res["asset_paths"][:, -1]))
    median_demon = float(np.median(gbm_res["demon_paths"][:, -1]))
    win_rate = float(np.mean(gbm_res["demon_paths"][:, -1] > 1.0) * 100.0)

    print("=== 3. SHANNON'S DEMON: ZERO-DRIFT SYNTHETIC ASSET (252 STEPS, 1,000 PATHS) ===")
    print(f"Theoretical Log-Growth g   : {gbm_res['theoretical_log_growth']:.6f} per step (0.5 * w * (1-w) * sigma^2)")
    print(f"Empirical Log-Growth g     : {gbm_res['empirical_log_growth']:.6f} per step")
    print(f"Buy-and-Hold Median Wealth : {median_asset:.4f}x (zero drift)")
    print(f"Shannon's Demon Median     : {median_demon:.4f}x (+{(median_demon - 1.0)*100:.1f}% return from pure volatility)")
    print(f"Paths Finishing Profitable : {win_rate:.1f}%")

    save_combined_plots(
        szilard_res,
        (asset_lat, demon_lat),
        gbm_res,
        "results/szilard_and_shannon_demon.png",
    )
    print("\nSaved 4-panel simulation chart to results/szilard_and_shannon_demon.png")


if __name__ == "__main__":
    main()