"""
Exhibit 11 — Western 成衣公司利潤模擬（Crystal Ball 仿真）
對應課程：Monte Carlo 模擬，模擬 5,000 次利潤分布
- 需求量 v：常態分布（μ=1050, σ=410）
- 單價   p：均勻分布（$20 ~ $26）
- 固定成本 cf = $10,000
- 變動成本 cv：三角形分布（min=6.75, mode=8.0, max=9.10）
- 利潤 Z = v*p - cf - v*cv
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

# ── 參數 ──────────────────────────────────────────
VOLUME_MEAN   = 1050
VOLUME_STD    = 410
PRICE_MIN     = 20
PRICE_MAX     = 26
FIXED_COST    = 10_000
VAR_COST_MIN  = 6.75
VAR_COST_MODE = 8.00
VAR_COST_MAX  = 9.10

N_TRIALS = 5000
np.random.seed(42)


def triangular_sample(n, low, mode, high):
    """三角形分布取樣（scipy）"""
    c = (mode - low) / (high - low)
    return stats.triang.rvs(c, loc=low, scale=(high - low), size=n)


def run_monte_carlo(n_trials: int) -> dict:
    # 假設變數抽樣
    volume   = np.random.normal(VOLUME_MEAN, VOLUME_STD, n_trials)
    volume   = np.maximum(volume, 0)   # 需求量不得為負
    price    = np.random.uniform(PRICE_MIN, PRICE_MAX, n_trials)
    var_cost = triangular_sample(n_trials, VAR_COST_MIN, VAR_COST_MODE, VAR_COST_MAX)

    # 利潤公式
    profit   = volume * price - FIXED_COST - volume * var_cost

    return {
        "volume":   volume,
        "price":    price,
        "var_cost": var_cost,
        "profit":   profit,
    }


def print_report(r: dict):
    p = r["profit"]
    n = len(p)
    mean  = np.mean(p)
    std   = np.std(p)
    med   = np.median(p)
    skew  = stats.skew(p)
    kurt  = stats.kurtosis(p)
    loss_prob = np.mean(p < 0) * 100
    ci95 = stats.t.interval(0.95, df=n-1, loc=mean, scale=stats.sem(p))
    perc5, perc95 = np.percentile(p, [5, 95])

    print(f"\n{'='*60}")
    print(f"Exhibit 11 — Crystal Ball Monte Carlo Report ({n:,} Trials)")
    print(f"{'='*60}")
    print(f"  Trials          : {n:,}")
    print(f"  Mean Profit     : ${mean:>12,.2f}")
    print(f"  Std Deviation   : ${std:>12,.2f}")
    print(f"  Median          : ${med:>12,.2f}")
    print(f"  Skewness        : {skew:>12.4f}")
    print(f"  Kurtosis        : {kurt:>12.4f}")
    print(f"  Min Profit      : ${np.min(p):>12,.2f}")
    print(f"  Max Profit      : ${np.max(p):>12,.2f}")
    print(f"  5th Percentile  : ${perc5:>12,.2f}")
    print(f"  95th Percentile : ${perc95:>12,.2f}")
    print(f"  Loss Probability: {loss_prob:>11.2f}%")
    print(f"  95% CI          : [${ci95[0]:,.2f}, ${ci95[1]:,.2f}]")
    print(f"{'='*60}")


def plot_results(r: dict):
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle("Exhibit 11 — Western Clothing Company Profit Simulation\n(Crystal Ball Monte Carlo, 5,000 Trials)",
                 fontsize=12, fontweight="bold")

    p = r["profit"]
    mean_p = np.mean(p)

    # ── 利潤分布直方圖（主圖）────────────────────
    ax = axes[0, 0]
    n_bins = 60
    counts, bins, patches = ax.hist(p, bins=n_bins, edgecolor="white", linewidth=0.4, color="steelblue", alpha=0.85)
    # 損益平衡以左的柱子染紅
    for patch, left in zip(patches, bins[:-1]):
        if left < 0:
            patch.set_facecolor("tomato")
    ax.axvline(0,      color="red",   linestyle="--", linewidth=2,   label="Break-even = $0")
    ax.axvline(mean_p, color="gold",  linestyle="--", linewidth=2,   label=f"Mean = ${mean_p:,.0f}")
    ax.set_title("Profit Distribution (5,000 Trials)")
    ax.set_xlabel("Profit ($)"); ax.set_ylabel("Frequency")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.legend(fontsize=8)

    # 損益平衡機率標注
    loss_prob = np.mean(p < 0) * 100
    ax.text(0.02, 0.95, f"Loss probability:\n{loss_prob:.1f}%",
            transform=ax.transAxes, va="top", fontsize=9, color="red",
            bbox={"boxstyle": "round", "facecolor": "lightyellow"})

    # ── 累積分布函數（CDF）────────────────────────
    ax = axes[0, 1]
    sorted_p = np.sort(p)
    cdf      = np.arange(1, len(p)+1) / len(p)
    ax.plot(sorted_p, cdf * 100, color="steelblue", linewidth=1.8)
    ax.axvline(0,      color="red",  linestyle="--", linewidth=1.5)
    ax.axhline(loss_prob, color="red", linestyle=":", linewidth=1.2,
               label=f"Loss prob = {loss_prob:.1f}%")
    ax.fill_between(sorted_p, cdf * 100, where=(sorted_p < 0), alpha=0.15, color="red")
    ax.set_title("Cumulative Distribution Function")
    ax.set_xlabel("Profit ($)"); ax.set_ylabel("Cumulative Probability (%)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.legend(fontsize=8)

    # ── 需求量分布 ─────────────────────────────
    ax = axes[0, 2]
    ax.hist(r["volume"], bins=40, color="mediumseagreen", edgecolor="white", alpha=0.85)
    ax.axvline(np.mean(r["volume"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Mean={np.mean(r['volume']):.0f}")
    ax.set_title(f"Demand Volume\nNormal(μ={VOLUME_MEAN}, σ={VOLUME_STD})")
    ax.set_xlabel("Volume (units)"); ax.set_ylabel("Frequency")
    ax.legend(fontsize=8)

    # ── 單價分布 ──────────────────────────────
    ax = axes[1, 0]
    ax.hist(r["price"], bins=30, color="mediumpurple", edgecolor="white", alpha=0.85)
    ax.axvline(np.mean(r["price"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Mean=${np.mean(r['price']):.2f}")
    ax.set_title(f"Unit Price\nUniform(${PRICE_MIN}, ${PRICE_MAX})")
    ax.set_xlabel("Price ($)"); ax.set_ylabel("Frequency")
    ax.legend(fontsize=8)

    # ── 變動成本分布 ──────────────────────────
    ax = axes[1, 1]
    ax.hist(r["var_cost"], bins=40, color="coral", edgecolor="white", alpha=0.85)
    ax.axvline(np.mean(r["var_cost"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Mean=${np.mean(r['var_cost']):.2f}")
    ax.set_title(f"Variable Cost\nTriangular({VAR_COST_MIN}, {VAR_COST_MODE}, {VAR_COST_MAX})")
    ax.set_xlabel("Variable Cost ($)"); ax.set_ylabel("Frequency")
    ax.legend(fontsize=8)

    # ── 利潤 vs 需求量散佈圖 ──────────────────
    ax = axes[1, 2]
    sample_idx = np.random.choice(len(p), 500, replace=False)
    sc = ax.scatter(r["volume"][sample_idx], p[sample_idx],
                    c=r["price"][sample_idx], cmap="coolwarm",
                    alpha=0.5, s=12)
    ax.axhline(0, color="red", linestyle="--", linewidth=1.5, label="Break-even")
    plt.colorbar(sc, ax=ax, label="Unit Price ($)")
    ax.set_title("Profit vs. Volume (colored by Price)\n[500 sample points]")
    ax.set_xlabel("Demand Volume"); ax.set_ylabel("Profit ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig("exhibit11_crystal_ball_simulation.png", dpi=150)
    plt.show()
    print("Saved: exhibit11_crystal_ball_simulation.png")


if __name__ == "__main__":
    r = run_monte_carlo(N_TRIALS)
    print_report(r)
    plot_results(r)
