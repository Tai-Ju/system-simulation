"""
Exhibit 4 & 5 — 訂購量決策模擬（存貨控制）
對應課程：每週訂購 1 / 2 / 3 / 4 台的方案比較
- 存貨邏輯：期末存貨 = MAX(0, 期初存貨 + 進貨 - 需求)
- 計算持有成本、缺貨損失、總利潤
- 比較四種訂購量方案，找出最佳訂購量
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

# ── 需求機率分配 ──────────────────────────────────
DEMAND_PROB   = [0.20, 0.40, 0.20, 0.10, 0.10]
DEMAND_VALUES = [0, 1, 2, 3, 4]

# ── 成本參數 ──────────────────────────────────────
UNIT_PRICE    = 4300   # 售價
UNIT_COST     = 2800   # 進價
HOLDING_COST  = 50     # 持有成本（元/台/週）
SHORTAGE_COST = 500    # 缺貨損失（元/台）

N_WEEKS = 100
np.random.seed(42)


def simulate_inventory(order_qty: int, n_weeks: int) -> dict:
    """
    模擬 n 週的存貨系統
    order_qty: 每週固定訂購量
    """
    demand = np.random.choice(DEMAND_VALUES, size=n_weeks, p=DEMAND_PROB)

    inventory      = np.zeros(n_weeks, dtype=int)
    sales          = np.zeros(n_weeks, dtype=int)
    shortage       = np.zeros(n_weeks, dtype=int)
    revenue        = np.zeros(n_weeks)
    holding_cost_w = np.zeros(n_weeks)
    shortage_cost_w= np.zeros(n_weeks)
    profit         = np.zeros(n_weeks)

    inv = order_qty   # 期初存貨

    for t in range(n_weeks):
        # 本週可賣 = min(需求, 現有存貨)
        sold       = min(demand[t], inv)
        short      = max(0, demand[t] - inv)
        end_inv    = max(0, inv - demand[t])

        inventory[t]       = inv
        sales[t]           = sold
        shortage[t]        = short
        revenue[t]         = sold * UNIT_PRICE
        holding_cost_w[t]  = end_inv * HOLDING_COST
        shortage_cost_w[t] = short * SHORTAGE_COST
        profit[t]          = revenue[t] - (order_qty * UNIT_COST) - holding_cost_w[t] - shortage_cost_w[t]

        # 下週期初存貨 = 本週期末 + 新訂購
        inv = end_inv + order_qty

    return {
        "demand":        demand,
        "inventory":     inventory,
        "sales":         sales,
        "shortage":      shortage,
        "revenue":       revenue,
        "holding_cost":  holding_cost_w,
        "shortage_cost": shortage_cost_w,
        "profit":        profit,
    }


def compare_order_quantities(order_options=(1, 2, 3, 4), n_weeks=N_WEEKS):
    results = {}
    print(f"\n{'='*70}")
    print(f"Exhibit 4 & 5 — Inventory Order Quantity Comparison ({n_weeks} weeks)")
    print(f"{'='*70}")
    print(f"{'Order Qty':>10} {'Avg Profit':>12} {'CI Lower':>12} {'CI Upper':>12} {'Avg Shortage':>14}")
    print(f"{'-'*70}")

    for qty in order_options:
        r = simulate_inventory(qty, n_weeks)
        mean = np.mean(r["profit"])
        ci = stats.t.interval(0.95, df=n_weeks-1, loc=mean, scale=stats.sem(r["profit"]))
        avg_short = np.mean(r["shortage"])
        results[qty] = {"sim": r, "mean": mean, "ci": ci, "avg_short": avg_short}
        print(f"{qty:>10}  ${mean:>11,.0f}  ${ci[0]:>11,.0f}  ${ci[1]:>11,.0f}  {avg_short:>12.3f}")

    best = max(results, key=lambda q: results[q]["mean"])
    print(f"\n  ★ Best order quantity: {best} unit(s)/week  (highest avg profit)\n")
    return results


def plot_comparison(results: dict):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Exhibit 4 & 5 — Inventory Order Quantity Decision Simulation", fontsize=13, fontweight="bold")

    qtys = sorted(results.keys())
    colors = ["steelblue", "coral", "mediumseagreen", "mediumpurple"]

    # ── 左上：各方案平均利潤 + 信賴區間 ─────────────
    ax = axes[0, 0]
    means = [results[q]["mean"] for q in qtys]
    ci_lo = [results[q]["ci"][0] for q in qtys]
    ci_hi = [results[q]["ci"][1] for q in qtys]
    yerr  = [[m - lo for m, lo in zip(means, ci_lo)],
             [hi - m for m, hi in zip(means, ci_hi)]]
    bars = ax.bar([f"Order {q}" for q in qtys], means, color=colors, edgecolor="white", alpha=0.85)
    ax.errorbar([f"Order {q}" for q in qtys], means, yerr=yerr, fmt="none", color="black", capsize=6, linewidth=1.5)
    ax.set_title("Average Weekly Profit by Order Quantity\n(with 95% Confidence Interval)")
    ax.set_ylabel("Avg Profit ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    best_q = max(qtys, key=lambda q: results[q]["mean"])
    bars[qtys.index(best_q)].set_edgecolor("gold"); bars[qtys.index(best_q)].set_linewidth(3)

    # ── 右上：各方案利潤分布箱型圖 ───────────────────
    ax = axes[0, 1]
    bp = ax.boxplot([results[q]["sim"]["profit"] for q in qtys],
                    labels=[f"Order {q}" for q in qtys],
                    patch_artist=True, medianprops={"color": "red", "linewidth": 2})
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color); patch.set_alpha(0.7)
    ax.set_title("Weekly Profit Distribution by Order Quantity")
    ax.set_ylabel("Weekly Profit ($)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))

    # ── 左下：最佳方案的存貨/需求時間序列 ────────────
    ax = axes[1, 0]
    best_sim = results[best_q]["sim"]
    weeks = range(1, N_WEEKS + 1)
    ax.plot(weeks, best_sim["inventory"], color="steelblue", linewidth=1.2, label="Beginning Inventory")
    ax.plot(weeks, best_sim["demand"],    color="coral",     linewidth=1.2, label="Demand")
    ax.plot(weeks, best_sim["sales"],     color="mediumseagreen", linewidth=1.2, label="Sales")
    ax.set_title(f"Order {best_q}: Inventory vs Demand (100 Weeks)")
    ax.set_xlabel("Week"); ax.set_ylabel("Units")
    ax.legend(fontsize=8)

    # ── 右下：缺貨率比較 ─────────────────────────────
    ax = axes[1, 1]
    shortage_rates = [np.mean(results[q]["sim"]["shortage"] > 0) * 100 for q in qtys]
    avg_shortages  = [results[q]["avg_short"] for q in qtys]
    x = np.arange(len(qtys))
    ax.bar(x - 0.2, shortage_rates, 0.4, label="Shortage Rate (%)", color=colors, alpha=0.8, edgecolor="white")
    ax2 = ax.twinx()
    ax2.plot(x, avg_shortages, "o--", color="black", linewidth=1.5, label="Avg Shortage (units)")
    ax.set_xticks(x); ax.set_xticklabels([f"Order {q}" for q in qtys])
    ax.set_title("Shortage Rate & Average Shortage by Order Quantity")
    ax.set_ylabel("Shortage Rate (%)"); ax2.set_ylabel("Avg Units Short")
    ax.legend(loc="upper right"); ax2.legend(loc="upper center")

    plt.tight_layout()
    plt.savefig("exhibit45_inventory_simulation.png", dpi=150)
    plt.show()
    print("Saved: exhibit45_inventory_simulation.png")


if __name__ == "__main__":
    results = compare_order_quantities()
    plot_comparison(results)
