"""
Exhibit 2 & 3 — Computer-World 電腦需求量模擬
對應課程：需求量模擬（15週示範 + 100週）
- 依機率分配產生隨機需求量
- 模擬 15 週 / 100 週
- 計算平均需求量、平均收入、95% 信賴區間
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

# ── 機率分配（對應 IF 巢狀函數）──────────────────
# 需求量:   0    1    2    3    4
DEMAND_PROB = [0.10, 0.20, 0.30, 0.25, 0.15]
DEMAND_VALUES = [0, 1, 2, 3, 4]
UNIT_REVENUE = 4300   # 每台收入（元）

np.random.seed(42)


def simulate_demand(n_weeks: int) -> np.ndarray:
    """模擬 n 週需求量，對應 Excel IF 巢狀函數"""
    return np.random.choice(DEMAND_VALUES, size=n_weeks, p=DEMAND_PROB)


def confidence_interval_95(data: np.ndarray):
    """計算 95% 信賴區間"""
    n = len(data)
    mean = np.mean(data)
    se = stats.sem(data)
    ci = stats.t.interval(0.95, df=n-1, loc=mean, scale=se)
    return mean, ci[0], ci[1]


def run_simulation(n_weeks: int, label: str):
    demand = simulate_demand(n_weeks)
    revenue = demand * UNIT_REVENUE
    mean_d, ci_lo_d, ci_hi_d = confidence_interval_95(demand)
    mean_r, ci_lo_r, ci_hi_r = confidence_interval_95(revenue)

    print(f"\n{'='*55}")
    print(f"Exhibit 2/3 — {label} ({n_weeks} Weeks)")
    print(f"{'='*55}")
    print(f"  Total demand   : {demand.sum()} units")
    print(f"  Avg demand/wk  : {mean_d:.4f}  95% CI [{ci_lo_d:.4f}, {ci_hi_d:.4f}]")
    print(f"  Avg revenue/wk : ${mean_r:,.2f}  95% CI [${ci_lo_r:,.2f}, ${ci_hi_r:,.2f}]")
    print(f"  Total revenue  : ${revenue.sum():,}")

    # 理論期望值
    theoretical_mean = sum(d * p for d, p in zip(DEMAND_VALUES, DEMAND_PROB))
    print(f"\n  Theoretical E[X]: {theoretical_mean:.4f} (= 2.05)")
    print(f"{'='*55}")
    return demand, revenue


def plot_results(demand_15, demand_100):
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle("Exhibit 2 & 3 — Computer-World Demand Simulation", fontsize=13, fontweight="bold")

    # ── 上排：15 週 ────────────────────────────────
    ax = axes[0, 0]
    weeks = range(1, 16)
    ax.bar(weeks, demand_15, color="steelblue", edgecolor="white")
    ax.axhline(np.mean(demand_15), color="red", linestyle="--", linewidth=1.5, label=f"Mean={np.mean(demand_15):.2f}")
    ax.set_title("15-Week Simulation — Weekly Demand")
    ax.set_xlabel("Week"); ax.set_ylabel("Demand (units)")
    ax.set_xticks(weeks); ax.legend()

    ax = axes[0, 1]
    counts_15 = [np.sum(demand_15 == d) / len(demand_15) for d in DEMAND_VALUES]
    bars = ax.bar(DEMAND_VALUES, counts_15, color="coral", edgecolor="white", label="Simulated")
    ax.bar(DEMAND_VALUES, DEMAND_PROB, color="none", edgecolor="navy", linewidth=2, linestyle="--", label="Theoretical")
    ax.set_title("15-Week: Simulated vs Theoretical Probability")
    ax.set_xlabel("Demand"); ax.set_ylabel("Probability")
    ax.set_xticks(DEMAND_VALUES); ax.legend()

    # ── 下排：100 週 ───────────────────────────────
    ax = axes[1, 0]
    ax.plot(range(1, 101), demand_100, color="steelblue", linewidth=0.8, alpha=0.7)
    cumulative_mean = np.cumsum(demand_100) / np.arange(1, 101)
    ax.plot(range(1, 101), cumulative_mean, color="red", linewidth=2, label="Cumulative Mean")
    ax.axhline(2.05, color="green", linestyle="--", linewidth=1.5, label="Theoretical E[X]=2.05")
    ax.set_title("100-Week Simulation — Convergence of Mean")
    ax.set_xlabel("Week"); ax.set_ylabel("Demand / Cumulative Mean")
    ax.legend()

    ax = axes[1, 1]
    counts_100 = [np.sum(demand_100 == d) / len(demand_100) for d in DEMAND_VALUES]
    ax.bar(DEMAND_VALUES, counts_100, color="mediumseagreen", edgecolor="white", label="Simulated (100w)")
    ax.bar(DEMAND_VALUES, DEMAND_PROB, color="none", edgecolor="navy", linewidth=2, linestyle="--", label="Theoretical")
    ax.set_title("100-Week: Simulated vs Theoretical Probability")
    ax.set_xlabel("Demand"); ax.set_ylabel("Probability")
    ax.set_xticks(DEMAND_VALUES); ax.legend()

    plt.tight_layout()
    plt.savefig("exhibit23_demand_simulation.png", dpi=150)
    plt.show()
    print("Saved: exhibit23_demand_simulation.png")


if __name__ == "__main__":
    demand_15, revenue_15   = run_simulation(15,  "15-Week Demo (Exhibit 2)")
    demand_100, revenue_100 = run_simulation(100, "100-Week Simulation (Exhibit 3)")
    plot_results(demand_15, demand_100)
