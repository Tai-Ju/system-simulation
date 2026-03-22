"""
Exhibit 0 & 1 — 隨機數產生基礎
對應課程：Excel RAND() 函數示範
- 產生 0~1 均勻隨機數
- 產生 0~99 整數隨機數
- 常態分布取樣
- 均勻分布取樣
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = ['DejaVu Sans']

# ── 參數 ──────────────────────────────────────────
N = 100          # 產生隨機數個數
NORM_MEAN = 50   # 常態分布平均數
NORM_STD  = 2    # 常態分布標準差
UNIF_A    = 0    # 均勻分布下界
UNIF_B    = 99   # 均勻分布上界

np.random.seed(42)


def generate_random_numbers(n: int):
    """產生四種類型的隨機數，對應 Excel 公式"""
    return {
        "uniform_01":    np.random.uniform(0, 1, n),           # =RAND()
        "uniform_0_99":  np.random.randint(0, 100, n),         # =INT(RAND()*100)
        "normal":        np.random.normal(NORM_MEAN, NORM_STD, n),  # =NORM.INV(RAND(),mean,std)
        "uniform_ab":    np.random.uniform(UNIF_A, UNIF_B, n), # =a+(b-a)*RAND()
    }


def plot_distributions(data: dict):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Exhibit 0 & 1 — Random Number Generation", fontsize=14, fontweight="bold")

    configs = [
        ("uniform_01",  "Uniform [0, 1]\n(Excel: =RAND())",          "steelblue"),
        ("uniform_0_99","Uniform Integer [0, 99]\n(Excel: =INT(RAND()*100))", "coral"),
        ("normal",      f"Normal (μ={NORM_MEAN}, σ={NORM_STD})\n(Excel: =NORM.INV(RAND(),mean,std))", "mediumseagreen"),
        ("uniform_ab",  f"Uniform [{UNIF_A}, {UNIF_B}]\n(Excel: =a+(b-a)*RAND())", "mediumpurple"),
    ]

    for ax, (key, title, color) in zip(axes.flat, configs):
        ax.hist(data[key], bins=20, color=color, edgecolor="white", alpha=0.85)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Value")
        ax.set_ylabel("Frequency")
        ax.axvline(np.mean(data[key]), color="black", linestyle="--", linewidth=1.2, label=f"Mean={np.mean(data[key]):.2f}")
        ax.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig("exhibit01_random_numbers.png", dpi=150)
    plt.show()
    print("Saved: exhibit01_random_numbers.png")


def print_summary(data: dict):
    print("\n" + "="*55)
    print("Exhibit 0 & 1 — Random Number Summary (n={})".format(N))
    print("="*55)
    labels = {
        "uniform_01":   "Uniform [0,1]  ",
        "uniform_0_99": "Uniform Int 0-99",
        "normal":       "Normal dist    ",
        "uniform_ab":   "Uniform [a,b]  ",
    }
    for key, arr in data.items():
        print(f"  {labels[key]}  mean={np.mean(arr):.3f}  std={np.std(arr):.3f}  min={np.min(arr):.1f}  max={np.max(arr):.1f}")
    print("="*55)


if __name__ == "__main__":
    data = generate_random_numbers(N)
    print_summary(data)
    plot_distributions(data)
