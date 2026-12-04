# Maxwell's Demon, the Szilárd Engine, and Shannon's Demon

A Python simulation connecting statistical mechanics, information theory, and portfolio rebalancing. This repository models Leó Szilárd's single-molecule heat engine and demonstrates how thermal ratcheting translates into **Shannon's Demon** (volatility harvesting)—generating positive geometric compound return from a zero-drift volatile asset through constant-proportion rebalancing.

## Theoretical Background

### 1. Maxwell's Demon and Landauer's Principle
In Maxwell's 1867 thought experiment, a microscopic observer sorts fast and slow gas molecules between two chambers at equal temperature, creating a temperature differential without performing direct mechanical work and seemingly violating the Second Law of Thermodynamics ($\Delta S_{\text{total}} \ge 0$).

Leó Szilárd (1929) and Rolf Landauer (1961) resolved the paradox by linking physical entropy to Shannon information:
- Observing which half of a divided chamber a molecule occupies reduces its positional uncertainty by $1\text{ bit}$ ($\Delta S_{\text{gas}} = -k_B \ln 2$).
- Allowing the single-molecule ideal gas ($PV = k_B T$) to expand isothermally from $V/2$ back to $V$ extracts mechanical work:
  $$W_{\text{extracted}} = \int_{V/2}^{V} \frac{k_B T}{V}\,dV = k_B T \ln 2$$
- To reset the demon's 1-bit memory register for the next cycle, Landauer's Principle requires dissipating at least $Q_{\text{erase}} \ge k_B T \ln 2$ as heat into the environment, preserving $\Delta S_{\text{total}} \ge 0$.

### 2. Thermal Ratcheting and Volatility Harvesting
A thermal ratchet rectifies symmetric, zero-mean random fluctuations into directional progress by enforcing a periodic reset rule. In quantitative finance, **Shannon's Demon** splits capital equally ($w = 0.5$) between a volatile, zero-drift asset and risk-free cash, rebalancing at every step:
- **Discrete Lattice ($u = 2.0, d = 0.5$):** A buy-and-hold position alternates between $1.0\times$ and $2.0\times$ with $0\%$ net growth over full cycles. A 50/50 rebalanced portfolio multiplies by $0.5(2.0) + 0.5(1.0) = 1.5$ on up moves and $0.5(0.5) + 0.5(1.0) = 0.75$ on down moves, compounding by $1.5 \times 0.75 = 1.125$ every two steps.
- **Continuous Geometric Random Walk ($\mathbb{E}[\ln(S_{t+1}/S_t)] = 0$):** For an asset with zero log-drift and step volatility $\sigma$, constant rebalancing at weight $w$ yields an expected log-growth rate of:
  $$g(w) = \frac{1}{2} w(1 - w)\sigma^2 > 0$$
  Maximized at $w^* = 0.5$, producing $g^* = \frac{1}{8}\sigma^2$ purely by selling into upward excursions and buying into downward dips.

## Outputs

![Szilárd Engine and Shannon's Demon Simulation](results/szilard_and_shannon_demon.png)

## Project Structure

```text
shannons-demon/
├── results/
│   └── szilard_and_shannon_demon.png   # Four-panel thermodynamic and portfolio simulation plot
├── src/
│   ├── szilard_engine.py               # Single-molecule Szilárd engine and Landauer erasure model
│   ├── shannon_demon.py                # Binary lattice and zero-drift GBM rebalancing simulator
│   └── main.py                         # Runs simulations, prints mathematical metrics, and exports plot
├── requirements.txt                    # numpy, matplotlib
└── README.md
