# -*- coding: utf-8 -*-
"""「同心存」v2 测算模型：时间阶梯定价 + 三情景 + 修正口径。

v2 相对 v1 的口径修正：
1. 利差一律按【日均余额】× (FTP − 付息率) 计，付息率不含任何权益成本；
2. 权益成本不再是产品专属成本（权益已剥离为全行统一服务），损益表不再计提；
3. 中收按【平均客户数】(期初+期末)/2 计，不用期末数；
4. 营销预算全额入表（获客 + 品牌 + 渠道）；
5. IT 只计一次：1,200 万资本化，按 3 年摊销 400 万/年，不再单列一次性支出；
6. 挂牌利率改用股份行口径；期限结构随年份拉长（产品成功＝久期变长＝成本上升）；
7. 首年给三情景区间，不再宣称单点为正。
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASE = Path(__file__).resolve().parent
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- 视觉规范
C_NAVY = "#123A6B"
C_GOLD = "#C9A227"
C_TEAL = "#2E9CA6"
C_GREY = "#8A94A6"
C_RED = "#B4483C"
C_INK = "#1F2937"
C_BG = "#FFFFFF"
C_LIGHT = "#E8EDF4"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Arial"],
    "axes.unicode_minus": False,
    "figure.facecolor": C_BG,
    "axes.facecolor": C_BG,
    "axes.edgecolor": "#C9D2DE",
    "axes.labelcolor": C_INK,
    "text.color": C_INK,
    "xtick.color": "#4A5568",
    "ytick.color": "#4A5568",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# ---------------------------------------------------------------- 参数
PERIODS = ["2027E", "2028E", "2029E"]
FTP = 0.0180

# 股份行挂牌利率（年化）——答辩前请按本行实际挂牌价替换
BASE_RATE = {"活期": 0.0005, "3个月": 0.0070, "6个月": 0.0090,
             "1年": 0.0115, "2年": 0.0120, "3年": 0.0130}

# 期限结构逐年拉长：产品越成功，3 年期占比越高，成本越高（自反性已计入）
MIX = {
    "2027E": {"活期": .10, "3个月": .14, "6个月": .16, "1年": .35, "2年": .15, "3年": .10},
    "2028E": {"活期": .08, "3个月": .10, "6个月": .12, "1年": .30, "2年": .20, "3年": .20},
    "2029E": {"活期": .06, "3个月": .08, "6个月": .10, "1年": .25, "2年": .16, "3年": .35},
}

# 时间阶梯：等级 / 分数区间 / 最短连续存续月 / 加点(BP)
TIERS = [("V1", 0, 0, 0), ("V2", 200, 6, 5), ("V3", 450, 12, 10),
         ("V4", 750, 24, 15), ("V5", 1100, 36, 20)]
TIER_NAME = {"V1": "V1 · 起步", "V2": "V2 · 6 个月", "V3": "V3 · 12 个月",
             "V4": "V4 · 24 个月", "V5": "V5 · 36 个月"}
# 客户等级分布逐年演进（分数能凑，时间不能伪造，所以 V5 第三年才 3%）
DIST = {"2027E": [.85, .12, .03, .00, .00],
        "2028E": [.55, .28, .13, .04, .00],
        "2029E": [.38, .30, .20, .09, .03]}

CUSTOMERS = [300_000, 650_000, 1_000_000]
AVG_BAL = [26_000, 29_000, 32_000]
DAILY_RATIO = [0.60, 0.77, 0.83]
MID_CONV = [0.15, 0.20, 0.24]
MID_FEE = [260, 280, 300]
OPEX_FIXED = 4_000_000          # 1,200 万 IT 按 3 年摊销
OPEX_PER = 3.5
NEW_CUST = [300_000, 350_000, 350_000]
MKT = [24_000_000, 22_000_000, 21_000_000]   # 获客+品牌+渠道，全额入表

# 三情景乘数
SCEN = {
    "悲观": dict(cust=0.80, mkt=1.50, conv=0.50, ratio=-0.10, addon=5, label="悲观"),
    "基准": dict(cust=1.00, mkt=1.00, conv=1.00, ratio=0.00, addon=0, label="基准"),
    "乐观": dict(cust=1.15, mkt=0.85, conv=1.20, ratio=0.05, addon=0, label="乐观"),
}


def weighted_rate(mix, year):
    return sum(mix[k] * BASE_RATE[k] for k in mix)


def addon_of(year, extra=0.0):
    d = DIST[year]
    return sum(p * t[3] for p, t in zip(d, TIERS)) / 10000.0 + extra / 10000.0


def pnl(scen_name):
    sc = SCEN[scen_name]
    rows = []
    for i, y in enumerate(PERIODS):
        cust = CUSTOMERS[i] * sc["cust"]
        bal = cust * AVG_BAL[i]
        ratio = max(0.3, DAILY_RATIO[i] + sc["ratio"])
        daily = bal * ratio

        br = weighted_rate(MIX[y], y)
        ad = addon_of(y, sc["addon"])
        pay = br + ad
        spread = FTP - pay

        ftp_inc = daily * spread
        prev_cust = 0.0 if i == 0 else CUSTOMERS[i - 1] * sc["cust"]
        avg_cust = (prev_cust + cust) / 2
        mid = avg_cust * MID_CONV[i] * sc["conv"] * MID_FEE[i]
        opex = OPEX_FIXED + cust * OPEX_PER
        mkt = MKT[i] * sc["mkt"]
        net = ftp_inc + mid - opex - mkt
        rows.append(dict(period=y, cust=cust, bal=bal, daily=daily, base_rate=br,
                         addon=ad, pay=pay, spread=spread, ftp_inc=ftp_inc,
                         mid=mid, avg_cust=avg_cust, opex=opex, mkt=mkt, net=net))
    return rows


DATA = {k: pnl(k) for k in SCEN}
BASE_ROWS = DATA["基准"]
CUM = {k: sum(r["net"] for r in v) for k, v in DATA.items()}

# 对照情景：不用产品，靠加息券跟价到"挂牌 + 45BP"
FOLLOW_ADDON = 0.0045
follow_cost = {y: weighted_rate(MIX[y], y) + FOLLOW_ADDON for y in PERIODS}
base_cost = {r["period"]: r["pay"] for r in BASE_ROWS}
save_bp = {y: (follow_cost[y] - base_cost[y]) * 10000 for y in PERIODS}

# 敏感性（第三年基准）
b3 = BASE_ROWS[2]


def y3(avg_bal=None, addon_bp=None, conv=None, ratio=None, mkt_mult=1.0):
    y = "2029E"
    ab = AVG_BAL[2] if avg_bal is None else avg_bal
    ad = addon_of(y) if addon_bp is None else addon_bp / 10000
    cv = MID_CONV[2] if conv is None else conv
    rt = DAILY_RATIO[2] if ratio is None else ratio
    bal = CUSTOMERS[2] * ab
    daily = bal * rt
    sp = FTP - (weighted_rate(MIX[y], y) + ad)
    avg_cust = (CUSTOMERS[1] + CUSTOMERS[2]) / 2
    return (daily * sp + avg_cust * cv * MID_FEE[2]
            - (OPEX_FIXED + CUSTOMERS[2] * OPEX_PER) - MKT[2] * mkt_mult)


base_y3 = b3["net"]
SENS = sorted([
    ("户均余额 ±20%", y3(avg_bal=AVG_BAL[2] * 1.2), y3(avg_bal=AVG_BAL[2] * 0.8)),
    ("利率加点 ±10BP", y3(addon_bp=addon_of("2029E") * 10000 - 10), y3(addon_bp=addon_of("2029E") * 10000 + 10)),
    ("中收转化率 ±30%", y3(conv=MID_CONV[2] * 1.3), y3(conv=MID_CONV[2] * 0.7)),
    ("日均余额比率 ±5pp", y3(ratio=DAILY_RATIO[2] + 0.05), y3(ratio=DAILY_RATIO[2] - 0.05)),
    ("营销投放 ±50%", y3(mkt_mult=0.5), y3(mkt_mult=1.5)),
], key=lambda x: -(abs(x[1] - base_y3) + abs(x[2] - base_y3)))
SENS = [(n, h - base_y3, l - base_y3) for n, h, l in SENS]

# 单客经济性（统一用日均口径）
avg_daily_bal = AVG_BAL[2] * DAILY_RATIO[2]
ltv_year = (avg_daily_bal * b3["spread"]
            + MID_CONV[2] * MID_FEE[2] - OPEX_PER)
# 12% 年流失，5 年 (1-0.12)^t, t=1..5 的几何和
RET = 0.12
eff_years = sum((1 - RET) ** t for t in range(1, 6))
ltv = ltv_year * eff_years
cac = MKT[0] * SCEN["基准"]["mkt"] / NEW_CUST[0]

payload = dict(
    params=dict(ftp=FTP, base_rate=BASE_RATE, mix=MIX, tiers=TIERS, dist=DIST,
                follow_addon=FOLLOW_ADDON),
    scen=DATA, cum=CUM, follow_cost=follow_cost, base_cost=base_cost, save_bp=save_bp,
    sens=SENS, base_y3=base_y3,
    unit=dict(ltv_year=ltv_year, eff_years=eff_years, ltv=ltv, cac=cac, ratio=ltv / cac,
              avg_daily_bal=avg_daily_bal),
)
with open(BASE / "results.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- 表格
with open(OUT / "三情景测算.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["情景", "项目", "2027E", "2028E", "2029E", "三年累计"])
    for k in ("悲观", "基准", "乐观"):
        rows = DATA[k]
        for key, lab, unit_div in [("bal", "期末余额(亿元)", 1e8), ("daily", "日均余额(亿元)", 1e8),
                                   ("pay", "综合付息率(%)", None), ("spread", "FTP利差(BP)", None),
                                   ("ftp_inc", "利差收入(万元)", 1e4), ("mid", "交叉销售中收(万元)", 1e4),
                                   ("opex", "运营成本(万元)", 1e4), ("mkt", "营销投入(万元)", 1e4),
                                   ("net", "净贡献(万元)", 1e4)]:
            vals = []
            for r in rows:
                if key == "pay":
                    vals.append(f"{r['pay']*100:.3f}")
                elif key == "spread":
                    vals.append(f"{r['spread']*10000:.1f}")
                else:
                    vals.append(f"{r[key]/unit_div:,.1f}" if unit_div == 1e8 else f"{r[key]/unit_div:,.0f}")
            tot = ""
            if key == "net":
                tot = f"{sum(x['net'] for x in rows)/1e4:,.0f}"
            w.writerow([k, lab] + vals + [tot])

with open(OUT / "定价阶梯.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["等级", "分数门槛", "最短连续存续(月)", "加点(BP)", "3年期执行利率(%)"])
    for name, sc, m, bp in TIERS:
        w.writerow([name, sc, m, bp, f"{(BASE_RATE['3年']*100 + bp/100):.2f}"])

print("=== 结论摘要 ===")
for k in ("悲观", "基准", "乐观"):
    rows = DATA[k]
    print(f"{k}: 净贡献 " + " / ".join(f"{r['net']/1e4:,.0f}" for r in rows)
          + f" 万，累计 {CUM[k]/1e4:,.0f} 万")
print("付息率(基准): " + " / ".join(f"{r['pay']*100:.3f}%" for r in BASE_ROWS))
print("FTP利差(基准): " + " / ".join(f"{r['spread']*10000:.1f}BP" for r in BASE_ROWS))
print("对照成本: " + " / ".join(f"{follow_cost[y]*100:.3f}%" for y in PERIODS))
print("节省BP: " + " / ".join(f"{save_bp[y]:.1f}" for y in PERIODS))
print(f"LTV {ltv:.0f} 元 / CAC {cac:.0f} 元 = {ltv/cac:.1f} 倍，等效 {eff_years:.2f} 年")
print("敏感性:", [(n, round(h/1e4), round(l/1e4)) for n, h, l in SENS])


# ---------------------------------------------------------------- 图表
def save(fig, name):
    fig.savefig(FIG / name, dpi=200, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)


def style(ax, axis="y"):
    ax.grid(axis=axis, color="#E3E8EF", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)


# 图1 时间阶梯
def fig_ladder():
    xs, ys = [], []
    prev = 0
    for name, sc, m, bp in TIERS:
        xs += [prev, m]
        ys += [prev and 0, 0] if False else [0, 0]
        prev = m
    # 手动构造阶梯
    seg_x, seg_y = [0], [TIERS[0][3]]
    for name, sc, m, bp in TIERS[1:]:
        seg_x += [m, m]
        seg_y += [TIERS[[t[0] for t in TIERS].index(name) - 1][3], bp]
    seg_x += [40]
    seg_y += [TIERS[-1][3]]

    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    ax.step(seg_x[:-1], seg_y[:-1], where="post", color=C_NAVY, lw=3.2, zorder=4)
    ax.fill_between(seg_x[:-1], 0, seg_y[:-1], step="post", color=C_NAVY, alpha=0.08, zorder=1)

    for name, sc, m, bp in TIERS:
        ax.plot([m], [bp], "o", ms=10, mfc="white", mec=C_GOLD, mew=2.6, zorder=6)
        ax.annotate(f"{TIER_NAME[name]}\n+{bp}BP", (m, bp), xytext=(8, 12),
                    textcoords="offset points", fontsize=9.2, color=C_NAVY, fontweight="bold")
    ax.axhline(45, color=C_GOLD, lw=1.4, ls=(0, (4, 3)), zorder=2)
    ax.annotate("自律加点空间参考 45BP（未使用）", (0.5, 46.5), fontsize=9, color="#8A6A12")

    ax.set_xlim(-1, 40)
    ax.set_ylim(0, 52)
    ax.set_xticks([0, 6, 12, 24, 36])
    ax.set_xticklabels(["0", "6 个月", "12 个月", "24 个月", "36 个月"], fontsize=10.5)
    ax.set_xlabel("连续存续时间", fontsize=11)
    ax.set_ylabel("利率加点（BP）", fontsize=11)
    ax.set_title("时间阶梯：分数决定爬多高，时间决定什么时候到", fontsize=13.5,
                 color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig1_ladder.png")


# 图2 首年瀑布（基准）
def fig_waterfall():
    r = BASE_ROWS[0]
    steps = [("利差收入", r["ftp_inc"], C_NAVY),
             ("交叉销售\n中收", r["mid"], C_TEAL),
             ("运营\n成本", -r["opex"], "#D9BE6A"),
             ("营销\n投入", -r["mkt"], C_GOLD)]
    steps = [(n, v / 1e4, c) for n, v, c in steps]
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    run = 0
    for i, (name, v, c) in enumerate(steps):
        bottom = run if v >= 0 else run + v
        ax.bar(i, abs(v), bottom=bottom, color=c, width=0.58, zorder=3)
        ax.annotate(f"{v:+,.0f}", (i, bottom + abs(v)), ha="center", va="bottom",
                    fontsize=9.5, color=C_INK, xytext=(0, 4), textcoords="offset points")
        if i < len(steps) - 1:
            run += v
            ax.plot([i + 0.29, i + 0.71], [run, run], color="#B8C2D0", lw=0.9, ls=(0, (3, 2)), zorder=2)
    total = r["net"] / 1e4
    ax.bar(len(steps), total, color=C_RED, width=0.58, zorder=3)
    ax.annotate(f"{total:,.0f}", (len(steps), total), ha="center", va="bottom",
                fontsize=11, fontweight="bold", color=C_RED, xytext=(0, 5), textcoords="offset points")
    ax.set_xticks(range(len(steps) + 1))
    ax.set_xticklabels([s[0] for s in steps] + ["首年\n基准净贡献"], fontsize=9.8)
    ax.set_ylabel("万元", fontsize=11)
    ax.set_ylim(0, r["ftp_inc"] / 1e4 * 1.2)
    ax.set_title(f"首年基准：{total:,.0f} 万元（悲观 {DATA['悲观'][0]['net']/1e4:,.0f} 万，三情景见下页）",
                 fontsize=13, color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig2_waterfall.png")


# 图3 三情景
def fig_scenarios():
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    w = 0.24
    colors = {"悲观": C_GREY, "基准": C_NAVY, "乐观": C_TEAL}
    for j, k in enumerate(("悲观", "基准", "乐观")):
        vals = [r["net"] / 1e4 for r in DATA[k]]
        xs = [i + (j - 1) * w for i in range(3)]
        ax.bar(xs, vals, w, color=colors[k], label=f"{k}（三年累计 {CUM[k]/1e4:,.0f} 万）", zorder=3)
        for x, v in zip(xs, vals):
            ax.annotate(f"{v:,.0f}", (x, v), ha="center",
                        va="bottom" if v >= 0 else "top", fontsize=8.2,
                        color=C_INK, xytext=(0, 3 if v >= 0 else -3), textcoords="offset points")
    ax.axhline(0, color="#6B7280", lw=1.1, zorder=4)
    ax.set_xticks(range(3))
    ax.set_xticklabels(PERIODS, fontsize=11)
    ax.set_ylabel("净贡献（万元）", fontsize=11)
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    ax.set_ylim(min(r["net"] / 1e4 for r in DATA["悲观"]) * 1.35,
                max(r["net"] / 1e4 for r in DATA["乐观"]) * 1.18)
    ax.set_title("三情景：首年可为负，三年三情景均为正", fontsize=13.5,
                 color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig3_scenarios.png")


# 图4 等级演进
def fig_tiers():
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    names = [TIER_NAME[t[0]].split(" · ")[0] for t in TIERS]
    bottoms = [0, 0, 0]
    cols = [C_GREY, "#5C7FA8", C_TEAL, "#1E6E77", C_NAVY]
    for j, name in enumerate(names):
        vals = [DIST[y][j] * 100 for y in PERIODS]
        ax.bar(PERIODS, vals, bottom=bottoms, width=0.46, color=cols[j], label=TIER_NAME[TIERS[j][0]],
               zorder=3)
        for i, v in enumerate(vals):
            if v >= 5:
                ax.annotate(f"{v:.0f}%", (i, bottoms[i] + v / 2), ha="center", va="center",
                            fontsize=9, color="white", fontweight="bold")
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    for i, y in enumerate(PERIODS):
        ax.annotate(f"加权 +{addon_of(y)*10000:.1f}BP", (i, 101.5), ha="center",
                    fontsize=9.5, color="#8A6A12", fontweight="bold")
    ax.set_ylim(0, 112)
    ax.set_ylabel("客户占比（%）", fontsize=11)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9.5)
    ax.set_title("等级演进：第三年也只有 3% 的客户走到 V5", fontsize=13.5,
                 color=C_NAVY, pad=26, loc="left", fontweight="bold")
    save(fig, "fig4_tiers.png")


# 图5 敏感性
def fig_tornado():
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax, "x")
    labels = [s[0] for s in SENS] + ["监管要求清退\n（单列，不计入敏感性）"]
    lo = [s[2] / 1e4 for s in SENS] + [-(base_y3 + 3_000_000) / 1e4]
    hi = [s[1] / 1e4 for s in SENS] + [0]
    n = len(labels)
    for i in range(n):
        last = i == n - 1
        ax.barh(i, lo[i], color=C_RED if last else C_TEAL, height=0.55, zorder=3,
                hatch="//" if last else None, edgecolor="white" if last else None)
        if not last:
            ax.barh(i, hi[i], color=C_NAVY, height=0.55, zorder=3)
        ax.annotate(f"{lo[i]:+,.0f}", (lo[i], i), ha="right", va="center", fontsize=8.6,
                    color=C_RED if last else "#1E6E77", xytext=(-6, 0), textcoords="offset points",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.9) if last else None)
        if not last:
            ax.annotate(f"{hi[i]:+,.0f}", (hi[i], i), ha="left", va="center", fontsize=8.6,
                        color=C_NAVY, xytext=(6, 0), textcoords="offset points")
    ax.axvline(0, color="#6B7280", lw=1.1, zorder=4)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=9.8)
    ax.invert_yaxis()
    ax.set_xlabel(f"第三年净贡献相对基准的变动（万元，基准 {base_y3/1e4:,.0f} 万元）", fontsize=10.5)
    lim = max(abs(lo[-1]), max(abs(v) for v in lo)) * 1.3
    ax.set_xlim(-lim, lim * 0.55)
    ax.legend(handles=[Patch(color=C_NAVY, label="有利"), Patch(color=C_TEAL, label="不利"),
                       Patch(facecolor=C_RED, hatch="//", label="清退情景")],
              loc="lower right", frameon=False, fontsize=9)
    triple = base_y3 + sum(s[2] for s in SENS[:3]) if False else base_y3 + sum(
        sorted([s[2] for s in SENS])[:3])
    ax.set_title(f"敏感性：最不利于三变量叠加仍有 {triple/1e4:,.0f} 万；清退情景归零",
                 fontsize=12.8, color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig5_tornado.png")


fig_ladder()
fig_waterfall()
fig_scenarios()
fig_tiers()
fig_tornado()
print("figures done")
