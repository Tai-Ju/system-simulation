"""
Exhibit 7, 8, 9, 10 — Bigelow 公司機器故障模擬
對應課程：連續型分配機器故障模擬 + 維護計畫效益比較
- 無維護計畫：運轉時間 x = 2√(2r₁)，修復時間：間斷型分配
- 有維護計畫：運轉時間 x = 6√(r₁)，修復時間：改善後分配
- 目標：比較年損失，判斷 $20,000 維護費用是否值得
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

# ── 無維護計畫（Exhibit 7）────────────────────────
# 修復時間：1天:20%, 2天:35%, 3天:45%
REPAIR_TIME_WO  = [1, 2, 3]
REPAIR_PROB_WO  = [0.20, 0.35, 0.45]
BREAKDOWN_WO_FORMULA = lambda r: 2 * np.sqrt(2 * r)    # x = 2√(2r₁)

# ── 有維護計畫（Exhibit 8）────────────────────────
# 修復時間：1天:50%, 2天:30%, 3天:20%
REPAIR_TIME_W   = [1, 2, 3]
REPAIR_PROB_W   = [0.50, 0.30, 0.20]
BREAKDOWN_W_FORMULA  = lambda r: 6 * np.sqrt(r)        # x = 6√(r₁)

DOWNTIME_COST   = 2000   # 元/天
MA_ANNUAL_COST  = 20000  # 有維護計畫年費用
N_BREAKDOWNS    = 100    # 模擬次數
WEEKS_PER_YEAR  = 52

np.random.seed(42)


def simulate_breakdowns(n: int, formula, repair_times, repair_probs, label: str) -> dict:
    """
    模擬 n 次機器故障
    formula : 連續型反函數 x = f(r)
    """
    r1 = np.random.uniform(0, 1, n)
    run_times    = formula(r1)                                         # 故障前運轉時間（週）
    repair_days  = np.random.choice(repair_times, size=n, p=repair_probs)  # 修復天數
    downtime_cost= repair_days * DOWNTIME_COST

    cumulative_weeks = np.cumsum(run_times)
    total_weeks      = cumulative_weeks[-1]
    breakdowns_per_year = n / (total_weeks / WEEKS_PER_YEAR)
    annual_cost      = np.sum(downtime_cost) / (total_weeks / WEEKS_PER_YEAR)

    return {
        "label":              label,
        "run_times":          run_times,
        "repair_days":        repair_days,
        "downtime_cost":      downtime_cost,
        "cumulative_weeks":   cumulative_weeks,
        "avg_run_time":       np.mean(run_times),
        "avg_repair":         np.mean(repair_days),
        "breakdowns_per_yr":  breakdowns_per_year,
        "annual_downtime_cost": annual_cost,
    }


def print_comparison(wo: dict, w: dict):
    def ci95(arr):
        n = len(arr)
        mean = np.mean(arr)
        se = stats.sem(arr)
        lo, hi = stats.t.interval(0.95, df=n-1, loc=mean, scale=se)
        return mean, lo, hi

    mean_wo, lo_wo, hi_wo = ci95(wo["downtime_cost"])
    mean_w,  lo_w,  hi_w  = ci95(w["downtime_cost"])

    # 換算成年損失（以模擬期間推估）
    total_weeks_wo = wo["cumulative_weeks"][-1]
    total_weeks_w  = w["cumulative_weeks"][-1]
    yrs_wo = total_weeks_wo / WEEKS_PER_YEAR
    yrs_w  = total_weeks_w  / WEEKS_PER_YEAR

    print(f"\n{'='*70}")
    print(f"Exhibit 7-10 — Bigelow Machine Breakdown Simulation Comparison")
    print(f"{'='*70}")
    print(f"{'Metric':<35} {'w/o Maintenance':>16}  {'w/ Maintenance':>15}")
    print(f"{'-'*70}")
    print(f"{'Avg run time between breakdowns':<35} {wo['avg_run_time']:>14.3f} wk  {w['avg_run_time']:>13.3f} wk")
    print(f"{'Avg repair time':<35} {wo['avg_repair']:>14.3f} d   {w['avg_repair']:>13.3f} d")
    print(f"{'Est. breakdowns per year':<35} {wo['breakdowns_per_yr']:>14.1f}     {w['breakdowns_per_yr']:>13.1f}")
    print(f"{'Annual downtime cost (est.)':<35} ${wo['annual_downtime_cost']:>14,.0f}   ${w['annual_downtime_cost']:>13,.0f}")
    print(f"{'Annual maintenance program cost':<35} {'$0':>16}   ${MA_ANNUAL_COST:>13,}")
    annual_total_w = w['annual_downtime_cost'] + MA_ANNUAL_COST
    print(f"{'Total annual cost':<35} ${wo['annual_downtime_cost']:>14,.0f}   ${annual_total_w:>13,.0f}")
    print(f"\n  95% CI for single-breakdown downtime cost:")
    print(f"    w/o MA: ${mean_wo:,.0f}  [{lo_wo:,.0f}, {hi_wo:,.0f}]")
    print(f"    w/  MA: ${mean_w:,.0f}  [{lo_w:,.0f}, {hi_w:,.0f}]")
    diff = wo['annual_downtime_cost'] - annual_total_w
    decision = "✓ ADOPT maintenance plan" if diff > 0 else "✗ Maintenance plan NOT cost-effective"
    print(f"\n  Annual savings from MA: ${diff:,.0f}  → {decision}")
    print(f"{'='*70}")


def plot_comparison(wo: dict, w: dict):
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle("Exhibit 7–10 — Bigelow Machine Breakdown Simulation", fontsize=13, fontweight="bold")
    colors = {"wo": "tomato", "w": "steelblue"}

    # ── 運轉時間分布 ──────────────────────────────
    ax = axes[0, 0]
    ax.hist(wo["run_times"], bins=20, color=colors["wo"], alpha=0.7, label="w/o Maintenance\nx=2√(2r)")
    ax.hist(w["run_times"],  bins=20, color=colors["w"],  alpha=0.7, label="w/ Maintenance\nx=6√(r)")
    ax.axvline(wo["avg_run_time"], color="darkred",   linestyle="--", linewidth=1.5)
    ax.axvline(w["avg_run_time"],  color="darkblue",  linestyle="--", linewidth=1.5)
    ax.set_title("Time Between Breakdowns Distribution")
    ax.set_xlabel("Weeks"); ax.set_ylabel("Frequency")
    ax.legend(fontsize=8)

    # ── 修復天數分布 ──────────────────────────────
    ax = axes[0, 1]
    x = [1, 2, 3]
    width = 0.35
    ax.bar([xi - width/2 for xi in x],
           [np.mean(wo["repair_days"] == d) for d in x],
           width, color=colors["wo"], alpha=0.8, label="w/o MA  (20/35/45%)")
    ax.bar([xi + width/2 for xi in x],
           [np.mean(w["repair_days"] == d) for d in x],
           width, color=colors["w"],  alpha=0.8, label="w/ MA   (50/30/20%)")
    ax.plot(x, REPAIR_PROB_WO, "o--", color="darkred",  linewidth=1.5)
    ax.plot(x, REPAIR_PROB_W,  "s--", color="darkblue", linewidth=1.5)
    ax.set_title("Repair Time Distribution")
    ax.set_xlabel("Days"); ax.set_ylabel("Probability")
    ax.set_xticks(x); ax.legend(fontsize=8)

    # ── 每次故障成本比較 ──────────────────────────
    ax = axes[0, 2]
    ax.boxplot([wo["downtime_cost"], w["downtime_cost"]],
               labels=["w/o Maintenance", "w/ Maintenance"],
               patch_artist=True,
               boxprops={"facecolor": "lightyellow"},
               medianprops={"color": "red", "linewidth": 2})
    ax.set_title("Downtime Cost per Breakdown")
    ax.set_ylabel("Cost ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))

    # ── 累積損失（時間序列）─────────────────────────
    ax = axes[1, 0]
    ax.plot(range(1, N_BREAKDOWNS+1), np.cumsum(wo["downtime_cost"]),
            color=colors["wo"], linewidth=1.8, label="w/o Maintenance")
    ax.plot(range(1, N_BREAKDOWNS+1), np.cumsum(w["downtime_cost"]),
            color=colors["w"],  linewidth=1.8, label="w/ Maintenance")
    ax.set_title("Cumulative Downtime Cost over Breakdowns")
    ax.set_xlabel("Breakdown #"); ax.set_ylabel("Cumulative Cost ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.legend()

    # ── 年成本比較長條圖 ──────────────────────────
    ax = axes[1, 1]
    categories = ["w/o MA\n(Downtime only)", "w/ MA\n(Downtime)", "w/ MA\n(MA Fee)", "w/ MA\n(Total)"]
    values = [
        wo["annual_downtime_cost"],
        w["annual_downtime_cost"],
        MA_ANNUAL_COST,
        w["annual_downtime_cost"] + MA_ANNUAL_COST,
    ]
    bar_colors = ["tomato", "steelblue", "orange", "darkblue"]
    bars = ax.bar(categories, values, color=bar_colors, alpha=0.85, edgecolor="white")
    ax.axhline(wo["annual_downtime_cost"], color="darkred", linestyle="--", linewidth=1.5, label="w/o MA total cost")
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
                f"${val:,.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_title("Estimated Annual Cost Comparison")
    ax.set_ylabel("Annual Cost ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.legend(fontsize=8)

    # ── 模擬精度（信賴區間 vs 樣本數）───────────────
    ax = axes[1, 2]
    sample_sizes = [10, 20, 30, 50, 75, 100]
    ci_widths_wo = []
    ci_widths_w  = []
    for n in sample_sizes:
        d_wo = wo["downtime_cost"][:n]
        d_w  = w["downtime_cost"][:n]
        ci_wo = stats.t.interval(0.95, df=n-1, loc=np.mean(d_wo), scale=stats.sem(d_wo))
        ci_w  = stats.t.interval(0.95, df=n-1, loc=np.mean(d_w),  scale=stats.sem(d_w))
        ci_widths_wo.append(ci_wo[1] - ci_wo[0])
        ci_widths_w.append(ci_w[1] - ci_w[0])
    ax.plot(sample_sizes, ci_widths_wo, "o-", color=colors["wo"], linewidth=1.8, label="w/o Maintenance")
    ax.plot(sample_sizes, ci_widths_w,  "s-", color=colors["w"],  linewidth=1.8, label="w/ Maintenance")
    ax.set_title("95% CI Width vs. Sample Size\n(Simulation Precision)")
    ax.set_xlabel("# Breakdowns Simulated"); ax.set_ylabel("CI Width ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig("exhibit0710_machine_breakdown.png", dpi=150)
    plt.show()
    print("Saved: exhibit0710_machine_breakdown.png")


if __name__ == "__main__":
    wo = simulate_breakdowns(N_BREAKDOWNS, BREAKDOWN_WO_FORMULA, REPAIR_TIME_WO, REPAIR_PROB_WO, "w/o Maintenance")
    w  = simulate_breakdowns(N_BREAKDOWNS, BREAKDOWN_W_FORMULA,  REPAIR_TIME_W,  REPAIR_PROB_W,  "w/ Maintenance")
    print_comparison(wo, w)
    plot_comparison(wo, w)
