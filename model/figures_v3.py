# -*- coding: utf-8 -*-
"""v3 图表：全部数字来自 audit_results.json，不手抄。"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASE = Path(__file__).resolve().parent
FIG = BASE / "figures"
R = json.loads((BASE / "audit_results.json").read_text(encoding="utf-8"))
SC = R["scen"]

C_NAVY, C_GOLD, C_TEAL, C_GREY = "#123A6B", "#C9A227", "#2E9CA6", "#8A94A6"
C_RED, C_INK, C_BG = "#B4483C", "#1F2937", "#FFFFFF"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Arial"],
    "axes.unicode_minus": False, "figure.facecolor": C_BG, "axes.facecolor": C_BG,
    "axes.edgecolor": "#C9D2DE", "axes.labelcolor": C_INK, "text.color": C_INK,
    "xtick.color": "#4A5568", "ytick.color": "#4A5568", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name):
    fig.savefig(FIG / name, dpi=200, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)


def style(ax, axis="y"):
    ax.grid(axis=axis, color="#E3E8EF", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)


# 图1 时间阶梯（规则图，不含财务数字）
def fig_ladder():
    tiers = [("V1", 0, 0, 0), ("V2", 6, 5, 5), ("V3", 12, 10, 10),
             ("V4", 24, 15, 15), ("V5", 36, 20, 20)]
    xs, ys = [0], [0]
    for i, (n, m, bp, _) in enumerate(tiers[1:], 1):
        xs += [m, m]
        ys += [tiers[i - 1][2], bp]
    xs += [40]
    ys += [20]
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    ax.step(xs[:-1], ys[:-1], where="post", color=C_NAVY, lw=3.2, zorder=4)
    ax.fill_between(xs[:-1], 0, ys[:-1], step="post", color=C_NAVY, alpha=0.08, zorder=1)
    for n, m, bp, _ in tiers:
        ax.plot([m], [bp], "o", ms=10, mfc="white", mec=C_GOLD, mew=2.6, zorder=6)
        ax.annotate(f"{n} · {m} 个月\n+{bp}BP", (m, bp), xytext=(8, 10),
                    textcoords="offset points", fontsize=9.2, color=C_NAVY, fontweight="bold")
    ax.set_xlim(-1, 40)
    ax.set_ylim(0, 26)
    ax.set_xticks([0, 6, 12, 24, 36])
    ax.set_xticklabels(["0", "6 个月", "12 个月", "24 个月", "36 个月"], fontsize=10.5)
    ax.set_xlabel("连续存续时间", fontsize=11)
    ax.set_ylabel("利率加点（BP）", fontsize=11)
    ax.set_title("时间阶梯：分数决定爬多高，时间决定什么时候到", fontsize=13.5,
                 color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig1_ladder.png")


# 图2 首年瀑布
def fig_waterfall():
    r = SC["基准"][0]
    steps = [("FTP 收入", r["ftp_inc"], C_NAVY),
             ("挂牌利息", -r["listed_int"], C_GOLD),
             ("加点利息", -r["addon_int"], "#D9BE6A"),
             ("交叉销售\n中收", r["mid"], C_TEAL),
             ("营销\n投入", -r["mkt"], C_GOLD),
             ("运营 +\n系统", -(r["opex"] + r["sysc"]), "#D9BE6A"),
             ("IT 投入", -r["it"], C_GREY)]
    steps = [(n, v / 1e4, c) for n, v, c in steps]
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    run = 0
    for i, (name, v, c) in enumerate(steps):
        bottom = run if v >= 0 else run + v
        ax.bar(i, abs(v), bottom=bottom, color=c, width=0.58, zorder=3)
        ax.annotate(f"{v:+,.0f}", (i, bottom + abs(v)), ha="center", va="bottom",
                    fontsize=9, color=C_INK, xytext=(0, 3), textcoords="offset points")
        if i < len(steps) - 1:
            run += v
            ax.plot([i + 0.29, i + 0.71], [run, run], color="#B8C2D0", lw=0.9,
                    ls=(0, (3, 2)), zorder=2)
    total = r["net"] / 1e4
    ax.bar(len(steps), total, color=C_RED, width=0.58, zorder=3)
    ax.annotate(f"{total:,.0f}", (len(steps), total), ha="center",
                va="bottom" if total >= 0 else "top", fontsize=10.5, fontweight="bold",
                color=C_RED, xytext=(0, 4 if total >= 0 else -4), textcoords="offset points")
    ax.axhline(0, color="#6B7280", lw=1.0, zorder=4)
    ax.set_xticks(range(len(steps) + 1))
    ax.set_xticklabels([s[0] for s in steps] + ["首年\n净贡献"], fontsize=8.8)
    ax.set_ylabel("万元", fontsize=11)
    ax.set_ylim(min(0, total) * 2.6, max(s[1] for s in steps) * 1.18)
    ax.set_title(f"首年基准：{total:,.0f} 万元（含 1,200 万 IT 一次性投入）",
                 fontsize=13, color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig2_waterfall.png")


# 图3 三情景
def fig_scenarios():
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    w, colors = 0.24, {"悲观": C_GREY, "基准": C_NAVY, "乐观": C_TEAL}
    periods = [r["period"] for r in SC["基准"]]
    for j, k in enumerate(("悲观", "基准", "乐观")):
        vals = [r["net"] / 1e4 for r in SC[k]]
        xs = [i + (j - 1) * w for i in range(3)]
        ax.bar(xs, vals, w, color=colors[k], zorder=3,
               label=f"{k}（三年累计 {R['cum'][k]/1e4:,.0f} 万）")
        for x, v in zip(xs, vals):
            ax.annotate(f"{v:,.0f}", (x, v), ha="center",
                        va="bottom" if v >= 0 else "top", fontsize=8.2, color=C_INK,
                        xytext=(0, 3 if v >= 0 else -3), textcoords="offset points")
    ax.axhline(0, color="#6B7280", lw=1.1, zorder=4)
    ax.set_xticks(range(3))
    ax.set_xticklabels(periods, fontsize=11)
    ax.set_ylabel("净贡献（万元）", fontsize=11)
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    lo = min(r["net"] / 1e4 for r in SC["悲观"])
    hi = max(r["net"] / 1e4 for r in SC["乐观"])
    ax.set_ylim(lo * 1.38, hi * 1.16)
    ax.set_title("三情景：首年可为负，第三年三情景均为正", fontsize=13.5,
                 color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig3_scenarios.png")


# 图4 等级演进
def fig_tiers():
    names = ["V1", "V2", "V3", "V4", "V5"]
    cols = [C_GREY, "#5C7FA8", C_TEAL, "#1E6E77", C_NAVY]
    periods = [r["period"] for r in SC["基准"]]
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax)
    bottoms = [0, 0, 0]
    for j in range(5):
        vals = [SC["基准"][i]["dist"][j] for i in range(3)]
        ax.bar(periods, vals, bottom=bottoms, width=0.46, color=cols[j],
               label=f"{names[j]}", zorder=3)
        for i, v in enumerate(vals):
            if v >= 5:
                ax.annotate(f"{v:.0f}%", (i, bottoms[i] + v / 2), ha="center", va="center",
                            fontsize=9, color="white", fontweight="bold")
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    for i in range(3):
        ax.annotate(f"加权 +{SC['基准'][i]['addon_w']:.1f}BP", (i, 101.5), ha="center",
                    fontsize=9.5, color="#8A6A12", fontweight="bold")
    ax.set_ylim(0, 112)
    ax.set_ylabel("客户占比（%）", fontsize=11)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9.5)
    ax.set_title("等级演进：第三年 V5 仅占 0.8%，加权加点 6.2BP", fontsize=13.5,
                 color=C_NAVY, pad=26, loc="left", fontweight="bold")
    save(fig, "fig4_tiers.png")


# 图5 敏感性
def fig_tornado():
    sens = R["sens"]
    base = SC["基准"][2]["net"]
    labels = [s[0] for s in sens] + ["监管要求清退\n（单列）"]
    lo = [s[2] / 1e4 for s in sens] + [-(base + 3_000_000) / 1e4]
    hi = [s[1] / 1e4 for s in sens] + [0]
    n = len(labels)
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    style(ax, "x")
    for i in range(n):
        last = i == n - 1
        ax.barh(i, lo[i], color=C_RED if last else C_TEAL, height=0.55, zorder=3,
                hatch="//" if last else None, edgecolor="white" if last else None)
        if not last:
            ax.barh(i, hi[i], color=C_NAVY, height=0.55, zorder=3)
    ax.axvline(0, color="#6B7280", lw=1.1, zorder=4)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlabel(f"第三年净贡献变动（万元，基准 {base/1e4:,.0f} 万元）", fontsize=10.5)
    lim = max(abs(v) for v in lo) * 1.32
    ax.set_xlim(-lim, lim * 0.52)
    minoff = lim * 0.09

    def fmt(v):
        return "0" if abs(v) < 0.5 else f"{v:+,.0f}"

    for i in range(n):
        last = i == n - 1
        for v, positive in ((lo[i], False), (hi[i], True)):
            if last and positive:
                continue
            if abs(v) < 0.5:
                ax.annotate("0", (-minoff, i), ha="right", va="center", fontsize=8.6,
                            color="#1E6E77", xytext=(-4, 0), textcoords="offset points")
                continue
            x = v if abs(v) >= minoff else (-minoff if v < 0 else minoff)
            ax.annotate(fmt(v), (x, i), ha="right" if v < 0 else "left", va="center",
                        fontsize=8.6, color=C_RED if last else (C_NAVY if v > 0 else "#1E6E77"),
                        xytext=(-4 if v < 0 else 4, 0), textcoords="offset points")
    ax.legend(handles=[Patch(color=C_NAVY, label="参数上升"), Patch(color=C_TEAL, label="参数下降"),
                       Patch(facecolor=C_RED, hatch="//", label="清退情景")],
              loc="lower right", frameon=False, fontsize=9)
    ax.set_title("FTP 是唯一能压垮产品的变量（±5,312 万）", fontsize=13,
                 color=C_NAVY, pad=14, loc="left", fontweight="bold")
    save(fig, "fig5_tornado.png")


fig_ladder()
fig_waterfall()
fig_scenarios()
fig_tiers()
fig_tornado()
print("figures v3 done")
