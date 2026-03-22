"""
build_site.py
執行所有模擬 → 生成 index.html（GitHub Pages 靜態網站）
"""

import numpy as np
import scipy.stats as stats
import json, textwrap

class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)): return int(obj)
        if isinstance(obj, (np.floating,)): return float(obj)
        if isinstance(obj, np.ndarray): return obj.tolist()
        return super().default(obj)

np.random.seed(42)

# ════════════════════════════════════════════════════
# 模擬函數
# ════════════════════════════════════════════════════

def sim_exhibit01():
    N = 200
    return {
        "uniform01":    np.random.uniform(0,1,N).tolist(),
        "uniform099":   np.random.randint(0,100,N).tolist(),
        "normal":       np.random.normal(50,2,N).tolist(),
        "uniform_ab":   np.random.uniform(0,99,N).tolist(),
    }


def sim_exhibit23():
    PROB = [0.10,0.20,0.30,0.25,0.15]
    VALS = [0,1,2,3,4]
    d15  = np.random.choice(VALS,15,p=PROB).tolist()
    d100 = np.random.choice(VALS,100,p=PROB).tolist()
    cum_mean = (np.cumsum(d100)/np.arange(1,101)).tolist()
    return {"demand_15":d15, "demand_100":d100,
            "cum_mean":cum_mean, "theoretical":2.05,
            "probs":PROB, "vals":VALS}


def sim_exhibit45():
    PROB=[0.20,0.40,0.20,0.10,0.10]; VALS=[0,1,2,3,4]
    PRICE=4300; COST=2800; HOLD=50; SHORT=500; N=100
    results={}
    for qty in [1,2,3,4]:
        demand=np.random.choice(VALS,N,p=PROB)
        inv=qty; profits=[]
        inv_hist=[]; shortage_hist=[]
        for t in range(N):
            sold=min(demand[t],inv); short=max(0,demand[t]-inv)
            end_inv=max(0,inv-demand[t])
            rev=sold*PRICE; hcost=end_inv*HOLD; scost=short*SHORT
            profits.append(rev-(qty*COST)-hcost-scost)
            inv_hist.append(inv); shortage_hist.append(short)
            inv=end_inv+qty
        m=np.mean(profits)
        ci=stats.t.interval(0.95,df=N-1,loc=m,scale=stats.sem(profits))
        results[str(qty)]={"profits":profits,"mean":round(m,2),
                           "ci":[round(ci[0],2),round(ci[1],2)],
                           "inventory":inv_hist,"shortage":shortage_hist,
                           "demand":demand.tolist()}
    return results


def sim_exhibit06(n=20):
    AP=[0.20,0.40,0.30,0.10]; AV=[1,2,3,4]
    SP=[0.20,0.50,0.30];      SV=[0.5,1.0,2.0]
    intervals=np.random.choice(AV,n,p=AP)
    svc=np.random.choice(SV,n,p=SP)
    arr=np.zeros(n); ss=np.zeros(n); dep=np.zeros(n)
    wait=np.zeros(n); sojourn=np.zeros(n)
    arr[0]=0; ss[0]=0; dep[0]=svc[0]
    for i in range(1,n):
        arr[i]=arr[i-1]+intervals[i]
        ss[i]=max(arr[i],dep[i-1])
        dep[i]=ss[i]+svc[i]
        wait[i]=ss[i]-arr[i]
        sojourn[i]=dep[i]-arr[i]
    busy=np.sum(svc)/dep[-1]
    return {"batch":list(range(1,n+1)),
            "arrival":arr.tolist(),"service_start":ss.tolist(),
            "departure":dep.tolist(),"wait":wait.tolist(),
            "sojourn":sojourn.tolist(),"service_time":svc.tolist(),
            "util":round(busy,4),
            "avg_wait":round(float(np.mean(wait)),3),
            "avg_sojourn":round(float(np.mean(sojourn)),3),
            "pct_wait":round(float(np.mean(wait>0))*100,1)}


def sim_exhibit0710(n=100):
    def run(formula,rp,rprob,label):
        r1=np.random.uniform(0,1,n)
        run_t=formula(r1)
        rep=np.random.choice(rp,n,p=rprob)
        cost=(rep*2000).tolist()
        cum_wk=np.cumsum(run_t)
        yrs=cum_wk[-1]/52
        ann=float(np.sum(rep*2000)/yrs)
        m=float(np.mean(rep*2000))
        ci=stats.t.interval(0.95,df=n-1,loc=m,scale=stats.sem(rep*2000))
        return {"label":label,"run_times":run_t.tolist(),
                "repair_days":rep.tolist(),"cost":cost,
                "avg_run":round(float(np.mean(run_t)),3),
                "avg_rep":round(float(np.mean(rep)),3),
                "annual_cost":round(ann,0),
                "ci":[round(float(ci[0]),0),round(float(ci[1]),0)]}
    wo=run(lambda r:2*np.sqrt(2*r),[1,2,3],[0.20,0.35,0.45],"w/o Maintenance")
    w =run(lambda r:6*np.sqrt(r),  [1,2,3],[0.50,0.30,0.20],"w/ Maintenance")
    return {"wo":wo,"w":w,"ma_cost":20000}


def sim_exhibit11(n=5000):
    vol=np.maximum(np.random.normal(1050,410,n),0)
    price=np.random.uniform(20,26,n)
    c=(8-6.75)/(9.10-6.75)
    vc=stats.triang.rvs(c,loc=6.75,scale=9.10-6.75,size=n)
    profit=vol*price-10000-vol*vc
    loss_pct=float(np.mean(profit<0))*100
    ci=stats.t.interval(0.95,df=n-1,loc=float(np.mean(profit)),scale=float(stats.sem(profit)))
    # histogram bins
    counts,edges=np.histogram(profit,bins=60)
    return {"profit":profit.tolist(),
            "volume":vol.tolist(),"price":price.tolist(),"vc":vc.tolist(),
            "hist_counts":counts.tolist(),
            "hist_edges":edges.tolist(),
            "mean":round(float(np.mean(profit)),2),
            "std":round(float(np.std(profit)),2),
            "median":round(float(np.median(profit)),2),
            "loss_pct":round(loss_pct,2),
            "p5":round(float(np.percentile(profit,5)),2),
            "p95":round(float(np.percentile(profit,95)),2),
            "ci":[round(float(ci[0]),2),round(float(ci[1]),2)]}

# ════════════════════════════════════════════════════
# 生成 HTML
# ════════════════════════════════════════════════════

def build_html(data: dict) -> str:
    d = json.dumps(data, ensure_ascii=False, cls=NpEncoder)
    return f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>系統模擬 — Python 實作 | Tai-Ju Liu</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<style>
  :root {{
    --bg: #0f1117; --surface: #1a1d2e; --card: #222538;
    --accent: #6c8ebf; --accent2: #5da77d; --accent3: #e07b54;
    --text: #e8eaf0; --muted: #8890a8; --border: #2e3250;
    --tag-bg: #2a3060; --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: var(--bg); color: var(--text); font-family: 'Segoe UI', system-ui, sans-serif; display: flex; min-height: 100vh; }}

  /* ── Sidebar ── */
  #sidebar {{
    width: 260px; min-height: 100vh; background: var(--surface);
    border-right: 1px solid var(--border); padding: 28px 0;
    position: fixed; top: 0; left: 0; overflow-y: auto; z-index: 100;
  }}
  .sidebar-title {{
    padding: 0 20px 20px; font-size: 13px; color: var(--muted);
    text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;
    border-bottom: 1px solid var(--border); margin-bottom: 12px;
  }}
  .nav-item {{
    display: flex; align-items: center; gap: 10px;
    padding: 11px 20px; cursor: pointer; transition: all .2s;
    font-size: 14px; color: var(--muted); border-left: 3px solid transparent;
  }}
  .nav-item:hover {{ background: var(--card); color: var(--text); }}
  .nav-item.active {{ background: var(--card); color: var(--accent); border-left-color: var(--accent); font-weight: 600; }}
  .nav-num {{ font-size: 11px; background: var(--tag-bg); padding: 2px 7px; border-radius: 20px; font-weight: 700; }}
  .nav-desc {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}

  /* ── Main ── */
  #main {{ margin-left: 260px; flex: 1; padding: 36px 40px; max-width: 1200px; }}
  .page {{ display: none; }}
  .page.active {{ display: block; }}

  /* ── Hero ── */
  .hero {{ margin-bottom: 32px; }}
  .hero h1 {{ font-size: 26px; font-weight: 700; margin-bottom: 6px; }}
  .hero .sub {{ color: var(--muted); font-size: 14px; line-height: 1.6; }}
  .tag {{ display: inline-block; background: var(--tag-bg); color: var(--accent); font-size: 11px; padding: 3px 10px; border-radius: 20px; margin-right: 6px; margin-top: 8px; font-weight: 600; }}

  /* ── KPI cards ── */
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 14px; margin-bottom: 28px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px 20px; }}
  .kpi-label {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }}
  .kpi-value {{ font-size: 22px; font-weight: 700; color: var(--accent); }}
  .kpi-sub {{ font-size: 11px; color: var(--muted); margin-top: 4px; }}

  /* ── Chart card ── */
  .chart-card {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 24px; margin-bottom: 24px; }}
  .chart-title {{ font-size: 14px; font-weight: 600; margin-bottom: 16px; color: var(--text); }}
  .chart-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px; }}

  /* ── Table ── */
  .tbl-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  thead tr {{ background: var(--surface); }}
  th {{ padding: 10px 14px; text-align: left; color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: .8px; border-bottom: 1px solid var(--border); }}
  td {{ padding: 9px 14px; border-bottom: 1px solid var(--border); }}
  tr:hover td {{ background: rgba(108,142,191,.06); }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 20px; font-size: 11px; font-weight: 700; }}
  .badge-green {{ background: #1a3a2a; color: #5da77d; }}
  .badge-red   {{ background: #3a1a1a; color: #e07b54; }}
  .badge-blue  {{ background: var(--tag-bg); color: var(--accent); }}

  /* ── Formula box ── */
  .formula {{ background: var(--surface); border-left: 3px solid var(--accent); border-radius: 6px; padding: 12px 16px; font-family: 'Courier New', monospace; font-size: 13px; color: #a8c4e8; margin: 12px 0; }}

  /* ── Responsive ── */
  @media (max-width: 900px) {{
    #sidebar {{ display: none; }}
    #main {{ margin-left: 0; padding: 20px; }}
    .chart-grid {{ grid-template-columns: 1fr; }}
  }}

  /* ── Plotly override ── */
  .js-plotly-plot .plotly {{ border-radius: 8px; }}
</style>
</head>
<body>

<!-- ══ SIDEBAR ══════════════════════════════════════ -->
<nav id="sidebar">
  <div class="sidebar-title">系統模擬 實作</div>
  <div class="nav-item active" onclick="show('p0')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">01</span> 隨機數產生</div><div class="nav-desc">RAND() 基礎操作</div></div>
  </div>
  <div class="nav-item" onclick="show('p1')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">02</span> 需求量模擬</div><div class="nav-desc">Computer-World 15/100週</div></div>
  </div>
  <div class="nav-item" onclick="show('p2')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">03</span> 訂購量決策</div><div class="nav-desc">存貨控制最佳化</div></div>
  </div>
  <div class="nav-item" onclick="show('p3')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">04</span> 等候系統</div><div class="nav-desc">Burlingham Mills</div></div>
  </div>
  <div class="nav-item" onclick="show('p4')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">05</span> 機器故障</div><div class="nav-desc">Bigelow 維護計畫</div></div>
  </div>
  <div class="nav-item" onclick="show('p5')">
    <div><div style="display:flex;align-items:center;gap:8px"><span class="nav-num">06</span> Crystal Ball</div><div class="nav-desc">Western 成衣利潤</div></div>
  </div>
</nav>

<!-- ══ MAIN ══════════════════════════════════════════ -->
<main id="main">

<!-- ══ PAGE 0: Random Numbers ══ -->
<div class="page active" id="p0">
  <div class="hero">
    <h1>隨機數產生基礎</h1>
    <div class="sub">對應 Exhibit 0 &amp; 1 — RAND() 函數的四種應用，驗證各分配的均勻性</div>
    <span class="tag">RAND()</span><span class="tag">NORM.INV()</span><span class="tag">均勻分布</span><span class="tag">常態分布</span>
  </div>
  <div class="formula">
    =RAND() → uniform(0,1) &nbsp;|&nbsp; =INT(RAND()*100) → randint(0,99)<br>
    =NORM.INV(RAND(), μ, σ) → normal(μ, σ) &nbsp;|&nbsp; =a+(b-a)*RAND() → uniform(a,b)
  </div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">Uniform [0, 1] &nbsp;<code>=RAND()</code></div><div id="rn0"></div></div>
    <div class="chart-card"><div class="chart-title">Uniform Integer [0,99] &nbsp;<code>=INT(RAND()*100)</code></div><div id="rn1"></div></div>
    <div class="chart-card"><div class="chart-title">Normal (μ=50, σ=2) &nbsp;<code>=NORM.INV(RAND(),50,2)</code></div><div id="rn2"></div></div>
    <div class="chart-card"><div class="chart-title">Uniform [0, 99] &nbsp;<code>=a+(b-a)*RAND()</code></div><div id="rn3"></div></div>
  </div>
</div>

<!-- ══ PAGE 1: Demand ══ -->
<div class="page" id="p1">
  <div class="hero">
    <h1>Computer-World 需求量模擬</h1>
    <div class="sub">Exhibit 2 &amp; 3 — 依機率分配模擬電腦週需求量，觀察 100 週後收斂至理論期望值 E[X]=2.05</div>
    <span class="tag">IF 巢狀函數</span><span class="tag">機率對應</span><span class="tag">大數法則</span>
  </div>
  <div class="formula">需求量對應：P(0)=10%, P(1)=20%, P(2)=30%, P(3)=25%, P(4)=15% → E[X] = 2.05</div>
  <div id="kpi_demand" class="kpi-grid"></div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">15 週模擬 — 週需求量</div><div id="d_15"></div></div>
    <div class="chart-card"><div class="chart-title">15 週 vs 100 週 — 機率分配比較</div><div id="d_prob"></div></div>
  </div>
  <div class="chart-card"><div class="chart-title">100 週累積平均需求量 — 收斂驗證</div><div id="d_conv"></div></div>
</div>

<!-- ══ PAGE 2: Inventory ══ -->
<div class="page" id="p2">
  <div class="hero">
    <h1>訂購量決策模擬</h1>
    <div class="sub">Exhibit 4 &amp; 5 — 比較每週訂購 1/2/3/4 台的存貨策略，找出期望利潤最高的方案</div>
    <span class="tag">存貨控制</span><span class="tag">缺貨損失</span><span class="tag">持有成本</span><span class="tag">95% CI</span>
  </div>
  <div class="formula">
    期末存貨 = MAX(0, 期初存貨 + 進貨 − 需求量)<br>
    週利潤 = 收入 − 進貨成本 − 持有成本($50/台) − 缺貨損失($500/台)
  </div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">各訂購量方案平均週利潤（含 95% CI）</div><div id="inv_bar"></div></div>
    <div class="chart-card"><div class="chart-title">利潤分布箱型圖</div><div id="inv_box"></div></div>
  </div>
  <div class="chart-card"><div class="chart-title">各方案比較表</div>
    <div class="tbl-wrap"><table id="inv_tbl"><thead><tr><th>訂購量</th><th>平均週利潤</th><th>95% CI 下限</th><th>95% CI 上限</th><th>建議</th></tr></thead><tbody id="inv_tbody"></tbody></table></div>
  </div>
</div>

<!-- ══ PAGE 3: Queuing ══ -->
<div class="page" id="p3">
  <div class="hero">
    <h1>Burlingham Mills 等候系統</h1>
    <div class="sub">Exhibit 6 — 模擬棉紗批次的到達→等候→染色服務，計算設施使用率與等候績效</div>
    <span class="tag">等候理論</span><span class="tag">甘特圖</span><span class="tag">MAX 公式</span>
  </div>
  <div class="formula">服務開始時刻 = MAX(到達時刻, 前一批離開時刻) &nbsp;→&nbsp; 等候時間 = 服務開始 − 到達</div>
  <div id="kpi_queue" class="kpi-grid"></div>
  <div class="chart-card"><div class="chart-title">甘特圖 — 每批等候時間 vs 服務時間</div><div id="q_gantt"></div></div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">各批次等候時間</div><div id="q_wait"></div></div>
    <div class="chart-card"><div class="chart-title">各批次停留時間（等候 + 服務）</div><div id="q_sojourn"></div></div>
  </div>
  <div class="chart-card"><div class="chart-title">明細表</div>
    <div class="tbl-wrap"><table><thead><tr><th>批次</th><th>到達時刻</th><th>服務開始</th><th>等候時間</th><th>服務時間</th><th>離開時刻</th><th>停留時間</th></tr></thead><tbody id="q_tbody"></tbody></table></div>
  </div>
</div>

<!-- ══ PAGE 4: Machine ══ -->
<div class="page" id="p4">
  <div class="hero">
    <h1>Bigelow 機器故障模擬</h1>
    <div class="sub">Exhibit 7–10 — 連續型反函數法模擬故障間隔，比較有無維護計畫的年度總成本</div>
    <span class="tag">連續型分配</span><span class="tag">反函數法</span><span class="tag">維護決策</span>
  </div>
  <div class="formula">
    無維護：x = 2√(2r₁) &nbsp;|&nbsp; 有維護：x = 6√(r₁)<br>
    決策：無維護年損失 > $20,000 → 採用維護計畫
  </div>
  <div id="kpi_machine" class="kpi-grid"></div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">故障間隔時間分布</div><div id="m_run"></div></div>
    <div class="chart-card"><div class="chart-title">年度成本比較</div><div id="m_cost"></div></div>
  </div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">修復天數分布</div><div id="m_rep"></div></div>
    <div class="chart-card"><div class="chart-title">累積停機損失</div><div id="m_cum"></div></div>
  </div>
</div>

<!-- ══ PAGE 5: Crystal Ball ══ -->
<div class="page" id="p5">
  <div class="hero">
    <h1>Western 成衣公司利潤模擬</h1>
    <div class="sub">Exhibit 11 — Crystal Ball 等效 Monte Carlo，5,000 次模擬利潤分布</div>
    <span class="tag">Monte Carlo</span><span class="tag">常態分布</span><span class="tag">三角形分布</span><span class="tag">均勻分布</span>
  </div>
  <div class="formula">
    Z = v × p − $10,000 − v × cv<br>
    v ~ Normal(1050, 410) &nbsp;|&nbsp; p ~ Uniform($20, $26) &nbsp;|&nbsp; cv ~ Triangular(6.75, 8.0, 9.10)
  </div>
  <div id="kpi_cb" class="kpi-grid"></div>
  <div class="chart-card"><div class="chart-title">利潤分布（5,000 次模擬）— 紅色為虧損區間</div><div id="cb_hist"></div></div>
  <div class="chart-grid">
    <div class="chart-card"><div class="chart-title">累積分布函數（CDF）</div><div id="cb_cdf"></div></div>
    <div class="chart-card"><div class="chart-title">假設變數分布</div><div id="cb_vars"></div></div>
  </div>
</div>

</main>

<!-- ══ SCRIPT ═══════════════════════════════════════ -->
<script>
const DATA = {d};

const COLORS = {{
  blue:'#6c8ebf', green:'#5da77d', orange:'#e07b54',
  purple:'#9b7bc7', red:'#e05454', yellow:'#c9a84c',
  blueFade:'rgba(108,142,191,0.18)', greenFade:'rgba(93,167,125,0.18)',
  orangeFade:'rgba(224,123,84,0.18)'
}};

const LAYOUT_BASE = {{
  paper_bgcolor:'transparent', plot_bgcolor:'transparent',
  font:{{color:'#8890a8', size:12, family:'Segoe UI, system-ui'}},
  margin:{{t:20,b:40,l:50,r:20}},
  xaxis:{{gridcolor:'#2e3250', zerolinecolor:'#2e3250'}},
  yaxis:{{gridcolor:'#2e3250', zerolinecolor:'#2e3250'}},
  legend:{{bgcolor:'rgba(0,0,0,0)', borderwidth:0}},
  height:300
}};

function layout(extra={{}}) {{ return Object.assign({{}}, LAYOUT_BASE, extra); }}
function fmt(n) {{ return '$' + n.toLocaleString('en-US', {{maximumFractionDigits:0}}); }}

// ── Show page ──────────────────────────────────────
function show(id) {{
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  const idx = {{'p0':0,'p1':1,'p2':2,'p3':3,'p4':4,'p5':5}}[id];
  document.querySelectorAll('.nav-item')[idx].classList.add('active');
  window.scrollTo(0,0);
  // lazy-render
  const fns = [renderP0,renderP1,renderP2,renderP3,renderP4,renderP5];
  if (!rendered[id]) {{ rendered[id]=true; fns[idx](); }}
}}
const rendered = {{}};

// ── P0: Random Numbers ──────────────────────────────
function renderP0() {{
  const d = DATA.ex01;
  const cfg = [
    ['rn0', d.uniform01,  'Uniform [0,1]',       COLORS.blue,   20],
    ['rn1', d.uniform099, 'Integer [0,99]',       COLORS.orange, 20],
    ['rn2', d.normal,     'Normal (μ=50,σ=2)',    COLORS.green,  20],
    ['rn3', d.uniform_ab, 'Uniform [0,99]',       COLORS.purple, 20],
  ];
  cfg.forEach(([id,vals,name,color,bins]) => {{
    Plotly.newPlot(id, [{{type:'histogram',x:vals,nbinsx:bins,name,
      marker:{{color:color,opacity:.8}},
      hovertemplate:'%{{x:.2f}}<br>count: %{{y}}<extra></extra>'}}],
      layout({{height:230,margin:{{t:10,b:35,l:45,r:15}}}}));
  }});
}}

// ── P1: Demand ──────────────────────────────────────
function renderP1() {{
  const d = DATA.ex23;
  const weeks15 = Array.from({{length:15}},(_,i)=>i+1);
  const weeks100 = Array.from({{length:100}},(_,i)=>i+1);

  // KPI
  const avg15 = d.demand_15.reduce((a,b)=>a+b,0)/15;
  const avg100 = d.demand_100.reduce((a,b)=>a+b,0)/100;
  document.getElementById('kpi_demand').innerHTML = `
    <div class="kpi"><div class="kpi-label">15週平均需求</div><div class="kpi-value">${{avg15.toFixed(3)}}</div><div class="kpi-sub">台/週</div></div>
    <div class="kpi"><div class="kpi-label">100週平均需求</div><div class="kpi-value">${{avg100.toFixed(3)}}</div><div class="kpi-sub">台/週</div></div>
    <div class="kpi"><div class="kpi-label">理論期望值 E[X]</div><div class="kpi-value">2.050</div><div class="kpi-sub">台/週</div></div>
    <div class="kpi"><div class="kpi-label">100週估計週收入</div><div class="kpi-value">${{fmt(avg100*4300)}}</div><div class="kpi-sub">@ $4,300/台</div></div>`;

  // 15週bar
  Plotly.newPlot('d_15',[{{type:'bar',x:weeks15,y:d.demand_15,marker:{{color:COLORS.blue,opacity:.85}},
    hovertemplate:'Week %{{x}}: %{{y}} units<extra></extra>'}},
    {{type:'scatter',x:[1,15],y:[avg15,avg15],mode:'lines',line:{{color:COLORS.orange,width:2,dash:'dash'}},name:`Mean=${{avg15.toFixed(2)}}`}}],
    layout({{height:250,xaxis:{{title:'Week'}},yaxis:{{title:'Demand'}},showlegend:true}}));

  // 機率比較
  const vals=[0,1,2,3,4];
  const theoretical=d.probs;
  const cnt15=vals.map(v=>d.demand_15.filter(x=>x==v).length/15);
  const cnt100=vals.map(v=>d.demand_100.filter(x=>x==v).length/100);
  Plotly.newPlot('d_prob',[
    {{type:'bar',x:vals,y:theoretical,name:'理論',marker:{{color:COLORS.blue,opacity:.7}}}},
    {{type:'bar',x:vals,y:cnt15,name:'15週',marker:{{color:COLORS.orange,opacity:.8}}}},
    {{type:'bar',x:vals,y:cnt100,name:'100週',marker:{{color:COLORS.green,opacity:.8}}}},
  ],layout({{height:250,barmode:'group',xaxis:{{title:'需求量'}},yaxis:{{title:'機率'}},showlegend:true}}));

  // 收斂
  Plotly.newPlot('d_conv',[
    {{type:'scatter',x:weeks100,y:d.cum_mean,mode:'lines',name:'累積平均',line:{{color:COLORS.blue,width:2}}}},
    {{type:'scatter',x:[1,100],y:[d.theoretical,d.theoretical],mode:'lines',name:`E[X]=${{d.theoretical}}`,line:{{color:COLORS.green,width:2,dash:'dash'}}}},
  ],layout({{height:280,xaxis:{{title:'Week'}},yaxis:{{title:'Cumulative Mean Demand'}},showlegend:true}}));
}}

// ── P2: Inventory ──────────────────────────────────
function renderP2() {{
  const d = DATA.ex45;
  const qtys = ['1','2','3','4'];
  const means = qtys.map(q=>d[q].mean);
  const ci_lo = qtys.map(q=>d[q].ci[0]);
  const ci_hi = qtys.map(q=>d[q].ci[1]);
  const errs_lo = means.map((m,i)=>m-ci_lo[i]);
  const errs_hi = means.map((m,i)=>ci_hi[i]-m);

  Plotly.newPlot('inv_bar',[{{
    type:'bar', x:qtys.map(q=>`Order ${{q}}`), y:means,
    error_y:{{type:'data',symmetric:false,array:errs_hi,arrayminus:errs_lo,visible:true,color:'#fff',thickness:2}},
    marker:{{color:[COLORS.blue,COLORS.green,COLORS.orange,COLORS.purple],opacity:.85}},
    hovertemplate:'%{{x}}<br>Avg Profit: $%{{y:,.0f}}<extra></extra>'
  }}],layout({{height:280,yaxis:{{title:'Avg Weekly Profit ($)'}},showlegend:false}}));

  Plotly.newPlot('inv_box', qtys.map((q,i)=>{{
    type:'box', y:d[q].profits, name:`Order ${{q}}`,
    marker:{{color:[COLORS.blue,COLORS.green,COLORS.orange,COLORS.purple][i]}},
    boxmean:true
  }}),layout({{height:280,yaxis:{{title:'Weekly Profit ($)'}},showlegend:false}}));

  // Table
  const best = qtys.reduce((a,b)=>d[a].mean>d[b].mean?a:b);
  const tbody = document.getElementById('inv_tbody');
  tbody.innerHTML = qtys.map(q=>`<tr>
    <td><strong>Order ${{q}}</strong></td>
    <td>${{fmt(d[q].mean)}}</td>
    <td>${{fmt(d[q].ci[0])}}</td>
    <td>${{fmt(d[q].ci[1])}}</td>
    <td><span class="badge ${{q===best?'badge-green':'badge-blue'}}">${{q===best?'★ 推薦':'–'}}</span></td>
  </tr>`).join('');
}}

// ── P3: Queuing ──────────────────────────────────
function renderP3() {{
  const d = DATA.ex06;
  // KPI
  document.getElementById('kpi_queue').innerHTML = `
    <div class="kpi"><div class="kpi-label">平均等候時間</div><div class="kpi-value">${{d.avg_wait}}</div><div class="kpi-sub">天/批</div></div>
    <div class="kpi"><div class="kpi-label">平均停留時間</div><div class="kpi-value">${{d.avg_sojourn}}</div><div class="kpi-sub">天/批</div></div>
    <div class="kpi"><div class="kpi-label">需等候比例</div><div class="kpi-value">${{d.pct_wait}}%</div><div class="kpi-sub">的批次需等候</div></div>
    <div class="kpi"><div class="kpi-label">設施使用率</div><div class="kpi-value">${{(d.util*100).toFixed(1)}}%</div><div class="kpi-sub">忙碌時間比</div></div>`;

  // Gantt
  const traces = [];
  d.batch.forEach((b,i) => {{
    if (d.wait[i]>0) traces.push({{
      type:'bar',orientation:'h',x:[d.wait[i]],base:[d.arrival[i]],
      y:[`Batch ${{b}}`],name:'等候',marker:{{color:COLORS.orange,opacity:.8}},
      legendgroup:'wait',showlegend:i===d.batch.findIndex((_,j)=>d.wait[j]>0),
      hovertemplate:`Batch ${{b}}<br>等候: ${{d.wait[i]}} days<extra></extra>`
    }});
    traces.push({{
      type:'bar',orientation:'h',x:[d.service_time[i]],base:[d.service_start[i]],
      y:[`Batch ${{b}}`],name:'服務',marker:{{color:COLORS.blue,opacity:.8}},
      legendgroup:'svc',showlegend:i===0,
      hovertemplate:`Batch ${{b}}<br>服務: ${{d.service_time[i]}} days<extra></extra>`
    }});
  }});
  Plotly.newPlot('q_gantt',traces,layout({{height:420,barmode:'stack',
    xaxis:{{title:'Time (days)'}},yaxis:{{autorange:'reversed'}},showlegend:true}}));

  Plotly.newPlot('q_wait',[{{type:'bar',x:d.batch,y:d.wait,marker:{{color:COLORS.orange,opacity:.8}},
    hovertemplate:'Batch %{{x}}: %{{y}} days<extra></extra>'}},
    {{type:'scatter',x:[d.batch[0],d.batch.at(-1)],y:[d.avg_wait,d.avg_wait],mode:'lines',
      line:{{color:'#fff',dash:'dash',width:1.5}},name:`Avg=${{d.avg_wait}}`}}],
    layout({{height:250,xaxis:{{title:'Batch'}},yaxis:{{title:'Wait (days)'}},showlegend:true}}));

  Plotly.newPlot('q_sojourn',[
    {{type:'bar',x:d.batch,y:d.sojourn,name:'停留',marker:{{color:COLORS.green,opacity:.8}}}},
    {{type:'bar',x:d.batch,y:d.service_time,name:'服務',marker:{{color:COLORS.blue,opacity:.8}}}},
    {{type:'scatter',x:[d.batch[0],d.batch.at(-1)],y:[d.avg_sojourn,d.avg_sojourn],mode:'lines',
      line:{{color:'#fff',dash:'dash',width:1.5}},name:`Avg=${{d.avg_sojourn}}`}}],
    layout({{height:250,barmode:'overlay',xaxis:{{title:'Batch'}},yaxis:{{title:'Time (days)'}},showlegend:true}}));

  // Table
  const tbody = document.getElementById('q_tbody');
  tbody.innerHTML = d.batch.map((b,i)=>`<tr>
    <td>${{b}}</td><td>${{d.arrival[i].toFixed(1)}}</td><td>${{d.service_start[i].toFixed(1)}}</td>
    <td><span class="badge ${{d.wait[i]>0?'badge-red':'badge-green'}}">${{d.wait[i].toFixed(1)}}</span></td>
    <td>${{d.service_time[i].toFixed(1)}}</td><td>${{d.departure[i].toFixed(1)}}</td>
    <td>${{d.sojourn[i].toFixed(1)}}</td></tr>`).join('');
}}

// ── P4: Machine ──────────────────────────────────
function renderP4() {{
  const wo=DATA.ex0710.wo, w=DATA.ex0710.w, mac=DATA.ex0710.ma_cost;
  const ann_total_w = w.annual_cost + mac;
  const savings = wo.annual_cost - ann_total_w;

  document.getElementById('kpi_machine').innerHTML = `
    <div class="kpi"><div class="kpi-label">無維護年損失</div><div class="kpi-value">${{fmt(wo.annual_cost)}}</div><div class="kpi-sub">停機損失</div></div>
    <div class="kpi"><div class="kpi-label">有維護年總成本</div><div class="kpi-value">${{fmt(ann_total_w)}}</div><div class="kpi-sub">停機 + 維護費</div></div>
    <div class="kpi"><div class="kpi-label">年節省金額</div><div class="kpi-value">${{fmt(savings)}}</div><div class="kpi-sub">${{savings>0?'✓ 建議採用':'✗ 不符效益'}}</div></div>
    <div class="kpi"><div class="kpi-label">平均故障間隔</div><div class="kpi-value">${{wo.avg_run}} wk</div><div class="kpi-sub">無維護 vs ${{w.avg_run}} wk</div></div>`;

  Plotly.newPlot('m_run',[
    {{type:'histogram',x:wo.run_times,name:'無維護',marker:{{color:COLORS.orange,opacity:.7}},nbinsx:25}},
    {{type:'histogram',x:w.run_times, name:'有維護',marker:{{color:COLORS.blue,  opacity:.7}},nbinsx:25}},
  ],layout({{height:260,barmode:'overlay',xaxis:{{title:'Weeks'}},showlegend:true}}));

  // 年成本bar
  const cats=['無維護\n(停機損失)','有維護\n(停機損失)','有維護\n(維護費)','有維護\n(合計)'];
  const vals=[wo.annual_cost,w.annual_cost,mac,ann_total_w];
  const barcolors=[COLORS.orange,COLORS.blue,COLORS.yellow,'#3a6db5'];
  Plotly.newPlot('m_cost',[{{
    type:'bar',x:cats,y:vals,marker:{{color:barcolors,opacity:.85}},
    text:vals.map(v=>fmt(v)),textposition:'outside',textfont:{{size:11}},
    hovertemplate:'%{{x}}<br>%{{text}}<extra></extra>'
  }},{{
    type:'scatter',x:cats,y:[wo.annual_cost,wo.annual_cost,wo.annual_cost,wo.annual_cost],
    mode:'lines',line:{{color:COLORS.red,dash:'dash',width:1.5}},name:'無維護基準'
  }}],layout({{height:260,yaxis:{{title:'年成本 ($)'}},showlegend:true}}));

  // 修復天數
  const days=[1,2,3];
  const cnt_wo=days.map(d=>wo.repair_days.filter(x=>x==d).length/wo.repair_days.length);
  const cnt_w =days.map(d=>w.repair_days.filter(x=>x==d).length/w.repair_days.length);
  Plotly.newPlot('m_rep',[
    {{type:'bar',x:days,y:cnt_wo,name:'無維護 (20/35/45%)',marker:{{color:COLORS.orange,opacity:.8}}}},
    {{type:'bar',x:days,y:cnt_w, name:'有維護 (50/30/20%)',marker:{{color:COLORS.blue,  opacity:.8}}}},
  ],layout({{height:260,barmode:'group',xaxis:{{title:'修復天數',tickvals:[1,2,3]}},yaxis:{{title:'比例'}},showlegend:true}}));

  // 累積損失
  const cum_wo=wo.cost.reduce((a,v,i)=>{{a.push((a[i-1]||0)+v);return a}},[]);
  const cum_w =w.cost.reduce((a,v,i)=>{{a.push((a[i-1]||0)+v);return a}},[]);
  const idx=Array.from({{length:wo.cost.length}},(_,i)=>i+1);
  Plotly.newPlot('m_cum',[
    {{type:'scatter',x:idx,y:cum_wo,name:'無維護',line:{{color:COLORS.orange,width:2}}}},
    {{type:'scatter',x:idx,y:cum_w, name:'有維護',line:{{color:COLORS.blue,  width:2}}}},
  ],layout({{height:260,xaxis:{{title:'故障次數'}},yaxis:{{title:'累積停機損失 ($)'}},showlegend:true}}));
}}

// ── P5: Crystal Ball ──────────────────────────────
function renderP5() {{
  const d = DATA.ex11;
  document.getElementById('kpi_cb').innerHTML = `
    <div class="kpi"><div class="kpi-label">平均利潤</div><div class="kpi-value">${{fmt(d.mean)}}</div><div class="kpi-sub">5,000次模擬</div></div>
    <div class="kpi"><div class="kpi-label">標準差</div><div class="kpi-value">${{fmt(d.std)}}</div><div class="kpi-sub">風險指標</div></div>
    <div class="kpi"><div class="kpi-label">虧損機率</div><div class="kpi-value" style="color:${{COLORS.red}}">${{d.loss_pct}}%</div><div class="kpi-sub">Profit < 0</div></div>
    <div class="kpi"><div class="kpi-label">95% CI</div><div class="kpi-value" style="font-size:15px">${{fmt(d.ci[0])}}</div><div class="kpi-sub">~ ${{fmt(d.ci[1])}}</div></div>
    <div class="kpi"><div class="kpi-label">5th Percentile</div><div class="kpi-value" style="font-size:16px">${{fmt(d.p5)}}</div><div class="kpi-sub">最差 5% 情境</div></div>
    <div class="kpi"><div class="kpi-label">95th Percentile</div><div class="kpi-value" style="font-size:16px">${{fmt(d.p95)}}</div><div class="kpi-sub">最佳 5% 情境</div></div>`;

  // histogram
  const edges=d.hist_edges, counts=d.hist_counts;
  const midpoints=edges.slice(0,-1).map((e,i)=>(e+edges[i+1])/2);
  const barColors=midpoints.map(x=>x<0?COLORS.orange:COLORS.blue);
  Plotly.newPlot('cb_hist',[{{
    type:'bar',x:midpoints,y:counts,marker:{{color:barColors,opacity:.85}},
    hovertemplate:'Profit: $%{{x:,.0f}}<br>Count: %{{y}}<extra></extra>'
  }},{{
    type:'scatter',x:[0,0],y:[0,Math.max(...counts)],mode:'lines',
    line:{{color:COLORS.red,width:2,dash:'dash'}},name:'Break-even'
  }},{{
    type:'scatter',x:[d.mean,d.mean],y:[0,Math.max(...counts)],mode:'lines',
    line:{{color:'#fff',width:2,dash:'dash'}},name:`Mean=${{fmt(d.mean)}}`
  }}],layout({{height:320,xaxis:{{title:'Profit ($)'}},yaxis:{{title:'Frequency'}},showlegend:true}}));

  // CDF
  const sorted=[...d.profit].sort((a,b)=>a-b);
  const cdf=sorted.map((_,i)=>(i+1)/sorted.length*100);
  const lossIdx=sorted.findIndex(x=>x>=0);
  Plotly.newPlot('cb_cdf',[
    {{type:'scatter',x:sorted,y:cdf,mode:'lines',line:{{color:COLORS.blue,width:2}},name:'CDF',fill:'tozeroy',fillcolor:COLORS.blueFade}},
    {{type:'scatter',x:[0,0],y:[0,100],mode:'lines',line:{{color:COLORS.red,dash:'dash',width:1.5}},name:'Break-even'}},
    {{type:'scatter',x:[sorted[0],0],y:[cdf[lossIdx]||d.loss_pct,d.loss_pct],mode:'lines',
      line:{{color:COLORS.red,dash:'dot',width:1}},name:`Loss prob=${{d.loss_pct}}%`}},
  ],layout({{height:280,xaxis:{{title:'Profit ($)'}},yaxis:{{title:'Cumulative %'}},showlegend:true}}));

  // 假設變數子圖
  const sample=n=>Array.from({{length:n}},(_,i)=>i);
  Plotly.newPlot('cb_vars',[
    {{type:'histogram',x:d.volume, name:'需求量 v',marker:{{color:COLORS.green, opacity:.7}},nbinsx:30,yaxis:'y'}},
    {{type:'histogram',x:d.price,  name:'單價 p',  marker:{{color:COLORS.purple,opacity:.7}},nbinsx:20,yaxis:'y2'}},
    {{type:'histogram',x:d.vc,     name:'變動成本', marker:{{color:COLORS.orange,opacity:.7}},nbinsx:30,yaxis:'y3'}},
  ],{{...layout({{height:280,showlegend:true}}),
    yaxis:{{title:'需求量',gridcolor:'#2e3250',domain:[0,0.3]}},
    yaxis2:{{title:'單價',gridcolor:'#2e3250',domain:[0.35,0.65]}},
    yaxis3:{{title:'變動成本',gridcolor:'#2e3250',domain:[0.7,1.0]}},
    xaxis:{{gridcolor:'#2e3250'}},grid:{{rows:3,columns:1,pattern:'independent'}},
  }});
}}

// ── Init: render first page ───────────────────────
rendered['p0'] = true;
renderP0();
</script>
</body>
</html>"""

# ════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Running all simulations...")
    all_data = {
        "ex01":   sim_exhibit01(),
        "ex23":   sim_exhibit23(),
        "ex45":   sim_exhibit45(),
        "ex06":   sim_exhibit06(20),
        "ex0710": sim_exhibit0710(100),
        "ex11":   sim_exhibit11(5000),
    }
    print("Generating HTML...")
    html = build_html(all_data)
    out = "index.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Done → {out}  ({len(html)//1024} KB)")
