"""
Exhibit 6 — Burlingham Mills 綿紗染色等候系統模擬
對應課程：等候系統（離散型隨機變數）
- 到達間隔時間：機率分配對應
- 服務時間：機率分配對應
- 核心公式：服務開始時刻 = MAX(到達時刻, 前一批離開時刻)
- 計算：平均等候時間、平均停留時間、使用率
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── 到達間隔時間分配 ──────────────────────────────
ARRIVAL_PROB     = [0.20, 0.40, 0.30, 0.10]
ARRIVAL_INTERVAL = [1,    2,    3,    4   ]   # 天

# ── 服務時間分配 ──────────────────────────────────
SERVICE_PROB = [0.20, 0.50, 0.30]
SERVICE_TIME = [0.5,  1.0,  2.0 ]   # 天

N_BATCHES = 20
np.random.seed(42)


def simulate_queuing(n_batches: int) -> dict:
    """
    模擬等候系統，回傳每批次的完整時刻表
    對應 Exhibit 6 的試算表欄位
    """
    # 隨機取樣
    intervals    = np.random.choice(ARRIVAL_INTERVAL, size=n_batches, p=ARRIVAL_PROB)
    service_times = np.random.choice(SERVICE_TIME,    size=n_batches, p=SERVICE_PROB)

    arrival      = np.zeros(n_batches)
    service_start= np.zeros(n_batches)
    departure    = np.zeros(n_batches)
    wait         = np.zeros(n_batches)
    sojourn      = np.zeros(n_batches)

    # 第 1 批：時刻 0 到達，立即服務
    arrival[0]       = 0.0
    service_start[0] = 0.0
    departure[0]     = service_times[0]
    wait[0]          = 0.0
    sojourn[0]       = service_times[0]

    for i in range(1, n_batches):
        arrival[i]       = arrival[i-1] + intervals[i]
        # ★ 核心公式：MAX(到達時刻, 前一批離開時刻)
        service_start[i] = max(arrival[i], departure[i-1])
        departure[i]     = service_start[i] + service_times[i]
        wait[i]          = service_start[i] - arrival[i]
        sojourn[i]       = departure[i] - arrival[i]

    return {
        "batch":          np.arange(1, n_batches + 1),
        "interval":       intervals,
        "service_time":   service_times,
        "arrival":        arrival,
        "service_start":  service_start,
        "departure":      departure,
        "wait":           wait,
        "sojourn":        sojourn,
    }


def print_table(r: dict):
    print(f"\n{'='*90}")
    print(f"Exhibit 6 — Burlingham Mills Queuing Simulation ({len(r['batch'])} Batches)")
    print(f"{'='*90}")
    header = f"{'Batch':>6} {'Interval':>9} {'Arrival':>8} {'Svc Start':>10} {'Wait':>6} {'Svc Time':>9} {'Departure':>10} {'Sojourn':>8}"
    print(header)
    print("-" * 90)
    for i in range(len(r["batch"])):
        print(f"{r['batch'][i]:>6}  {r['interval'][i]:>8.1f}  {r['arrival'][i]:>8.1f}  "
              f"{r['service_start'][i]:>9.1f}  {r['wait'][i]:>6.1f}  {r['service_time'][i]:>8.1f}  "
              f"{r['departure'][i]:>10.1f}  {r['sojourn'][i]:>8.1f}")

    total_time   = r["departure"][-1]
    busy_time    = np.sum(r["service_time"])
    utilization  = busy_time / total_time

    print(f"\n  Avg Waiting Time    : {np.mean(r['wait']):.3f} days")
    print(f"  Avg Sojourn Time    : {np.mean(r['sojourn']):.3f} days")
    print(f"  Batches with Wait>0 : {np.sum(r['wait'] > 0)}/{len(r['batch'])}  ({np.mean(r['wait'] > 0)*100:.1f}%)")
    print(f"  Facility Utilization: {utilization:.3f}  ({utilization*100:.1f}%)")
    print(f"  Total simulation span: {total_time:.1f} days")
    print(f"{'='*90}")


def plot_queuing(r: dict):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Exhibit 6 — Burlingham Mills Queuing System Simulation", fontsize=13, fontweight="bold")

    batches = r["batch"]

    # ── 左上：甘特圖（等候 + 服務）────────────────
    ax = axes[0, 0]
    for i, b in enumerate(batches):
        # 等候段（紅色）
        if r["wait"][i] > 0:
            ax.barh(b, r["wait"][i], left=r["arrival"][i], color="tomato", height=0.5, label="Waiting" if i == 0 else "")
        # 服務段（藍色）
        ax.barh(b, r["service_time"][i], left=r["service_start"][i], color="steelblue", height=0.5, label="In Service" if i == 0 else "")
    ax.set_xlabel("Time (days)"); ax.set_ylabel("Batch")
    ax.set_title("Gantt: Waiting vs Service Time")
    ax.legend(loc="lower right", fontsize=8)

    # ── 右上：等候時間分布 ────────────────────────
    ax = axes[0, 1]
    ax.bar(batches, r["wait"], color="tomato", edgecolor="white", alpha=0.85)
    ax.axhline(np.mean(r["wait"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Avg Wait = {np.mean(r['wait']):.2f} days")
    ax.set_xlabel("Batch"); ax.set_ylabel("Waiting Time (days)")
    ax.set_title("Waiting Time per Batch")
    ax.legend()

    # ── 左下：停留時間 ────────────────────────────
    ax = axes[1, 0]
    ax.bar(batches, r["sojourn"], color="mediumseagreen", edgecolor="white", alpha=0.85, label="Sojourn")
    ax.bar(batches, r["service_time"], color="steelblue", edgecolor="white", alpha=0.85, label="Service only")
    ax.axhline(np.mean(r["sojourn"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Avg Sojourn = {np.mean(r['sojourn']):.2f} days")
    ax.set_xlabel("Batch"); ax.set_ylabel("Time (days)")
    ax.set_title("Sojourn Time (Wait + Service) per Batch")
    ax.legend(fontsize=8)

    # ── 右下：累積平均等候時間 ────────────────────
    ax = axes[1, 1]
    cumulative_wait = np.cumsum(r["wait"]) / batches
    ax.plot(batches, cumulative_wait, color="tomato", linewidth=2, label="Cumulative Avg Wait")
    ax.axhline(np.mean(r["wait"]), color="black", linestyle="--", linewidth=1.5,
               label=f"Final Avg = {np.mean(r['wait']):.2f} days")
    # 閾值線：若 > 0.5 天考慮增設
    ax.axhline(0.5, color="orange", linestyle=":", linewidth=1.5, label="Threshold = 0.5 days")
    ax.set_xlabel("Batch"); ax.set_ylabel("Avg Waiting Time (days)")
    ax.set_title("Cumulative Average Waiting Time")
    ax.legend(fontsize=8)
    ax.fill_between(batches, cumulative_wait, 0.5,
                    where=(cumulative_wait > 0.5), alpha=0.15, color="red", label="Above threshold")

    plt.tight_layout()
    plt.savefig("exhibit06_queuing_simulation.png", dpi=150)
    plt.show()
    print("Saved: exhibit06_queuing_simulation.png")


if __name__ == "__main__":
    r = simulate_queuing(N_BATCHES)
    print_table(r)
    plot_queuing(r)
