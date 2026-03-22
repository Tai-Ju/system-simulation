# 系統模擬 — Python 實作

> 對應課程：**國立臺北護理健康大學 資訊管理系 — 系統模擬（實作應用）**  
> 原課程使用 Excel 試算表，本 repo 以 **純 Python + matplotlib** 重現所有模擬模組。

---

## 專案結構

```
simulation_project/
├── exhibit01_random_numbers.py       # Exhibit 0 & 1：隨機數產生基礎
├── exhibit23_demand_simulation.py    # Exhibit 2 & 3：Computer-World 需求量模擬
├── exhibit45_inventory_simulation.py # Exhibit 4 & 5：存貨訂購量決策模擬
├── exhibit06_queuing_simulation.py   # Exhibit 6：Burlingham Mills 等候系統
├── exhibit0710_machine_breakdown.py  # Exhibit 7–10：Bigelow 機器故障模擬
├── exhibit11_crystal_ball.py         # Exhibit 11：Western 成衣公司 Monte Carlo
└── README.md
```

---

## 各模組說明

### Exhibit 0 & 1 — 隨機數產生
**對應 Excel：** `RAND()`、`INT(RAND()*100)`、`NORM.INV()`  
產生四種類型的隨機數，並以直方圖驗證分布。

```bash
python exhibit01_random_numbers.py
```

---

### Exhibit 2 & 3 — Computer-World 需求量模擬
**對應 Excel：** IF 巢狀函數機率對應 + 100週模擬  
依機率分配模擬電腦週需求量，驗證模擬結果收斂至理論期望值 E[X] = 2.05。

| 需求量 | 機率  |
|--------|-------|
| 0      | 10%   |
| 1      | 20%   |
| 2      | 30%   |
| 3      | 25%   |
| 4      | 15%   |

```bash
python exhibit23_demand_simulation.py
```

---

### Exhibit 4 & 5 — 存貨訂購量決策模擬
**對應 Excel：** Exhibit 4（每週訂 1 台）、Exhibit 5（每週訂 2 台）  
加入存貨邏輯，比較每週訂購 1/2/3/4 台的方案，找出期望利潤最高的訂購量。

**核心公式：**
```
期末存貨 = MAX(0, 期初存貨 + 進貨 - 需求量)
週利潤   = 收入 - 進貨成本 - 持有成本 - 缺貨損失
```

```bash
python exhibit45_inventory_simulation.py
```

---

### Exhibit 6 — Burlingham Mills 等候系統
**對應 Excel：** Exhibit 6（離散型等候模擬）  
模擬棉紗批次的到達 → 等候 → 染色服務流程，計算設施使用率與等候績效。

**核心公式：**
```
服務開始時刻 = MAX(到達時刻, 前一批離開時刻)
等候時間     = 服務開始時刻 - 到達時刻
```

包含甘特圖視覺化每批的等候與服務時段。

```bash
python exhibit06_queuing_simulation.py
```

---

### Exhibit 7–10 — Bigelow 機器故障模擬
**對應 Excel：** Exhibit 7（無維護）、Exhibit 8（有維護）、Exhibit 9/10（比較）  
使用**反函數法**模擬連續型分配的機器故障時間，比較有無維護計畫的年度損失。

**連續型反函數公式：**
| 方案 | 運轉時間公式 | 分配 |
|------|-------------|------|
| 無維護 | `x = 2√(2r₁)` | f(x) = x/8 |
| 有維護 | `x = 6√(r₁)`  | f(x) = x/18 |

**決策標準：**
- 無維護年損失 > $20,000 → 採用維護計畫
- 無維護年損失 < $20,000 → 維護計畫不符效益

```bash
python exhibit0710_machine_breakdown.py
```

---

### Exhibit 11 — Crystal Ball（Monte Carlo 利潤模擬）
**對應 Excel：** Crystal Ball 插件的 Python 開源替代版  
模擬 5,000 次 Western 成衣公司利潤，產生完整統計報告。

| 假設變數 | 分配類型 | 參數 |
|----------|----------|------|
| 需求量 v | 常態分布 | μ=1050, σ=410 |
| 單價 p   | 均勻分布 | [$20, $26] |
| 變動成本 cv | 三角形分布 | [6.75, 8.0, 9.10] |

**利潤公式：** `Z = v × p − cf − v × cv`

```bash
python exhibit11_crystal_ball.py
```

---

## 環境需求

```bash
pip install numpy matplotlib scipy
```

Python 版本：3.8+

---

## 核心概念對照表

| Excel 公式 | Python 對應 |
|-----------|------------|
| `=RAND()` | `np.random.uniform(0, 1)` |
| `=INT(RAND()*100)` | `np.random.randint(0, 100)` |
| `=NORM.INV(RAND(), mean, std)` | `np.random.normal(mean, std)` |
| `=IF(...)` 巢狀機率對應 | `np.random.choice(values, p=probs)` |
| `=MAX(到達, 前批離開)` | `max(arrival, prev_departure)` |
| `=2*SQRT(2*RAND())` | `2 * np.sqrt(2 * np.random.uniform())` |
| `=AVERAGE()+1.96*STDEV()/SQRT(n)` | `scipy.stats.t.interval(0.95, ...)` |

---

## 作者

Tai-Ju Liu（劉玳如）  
GitHub：[github.com/Tai-Ju](https://github.com/Tai-Ju)  
碩士生，國立臺北護理健康大學 資訊管理所
