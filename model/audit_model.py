# -*- coding: utf-8 -*-
"""同心存 v3 财务模型（独立重建，不沿用旧数字）。

口径：
  产品总余额 B   -> 挂牌利息 + FTP 收入
  RB（合格留存余额）-> 加点利息
  代发沉淀额     -> 只进积分，不进 RB
  加点：V1..V5 = 0/5/10/15/20 BP，按等级加权，最高档不等于平均档
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

Y = ["2027E", "2028E", "2029E"]

# ---------------------------------------------------------------- 参数
# 挂牌利率（%）：来源=媒体公开报道口径（3Y 1.25% 已被"10万存三年 3750 元"报道印证），待本行价目表核实
RATE = {"活期": 0.0005, "3个月": 0.0070, "6个月": 0.0090,
        "1年": 0.0115, "2年": 0.0120, "3年": 0.0125}
# FTP（%）：设计假设，按期限匹配，1Y 1.68% 为经验中枢
FTP = {"活期": 0.0145, "3个月": 0.0155, "6个月": 0.0160,
       "1年": 0.0168, "2年": 0.0175, "3年": 0.0185}

# 期限结构：设计假设；随年份拉长（越成功久期越长，成本越高）
MIX = {
    "2027E": {"活期": .12, "3个月": .15, "6个月": .18, "1年": .30, "2年": .15, "3年": .10},
    "2028E": {"活期": .09, "3个月": .12, "6个月": .15, "1年": .28, "2年": .20, "3年": .16},
    "2029E": {"活期": .07, "3个月": .09, "6个月": .12, "1年": .25, "2年": .20, "3年": .27},
}

# 等级分布（%）：设计假设；V5 0.8% 为待验证情景（0.5%—1%），原 3% 假设废止
DIST = {
    "2027E": [70.0, 22.0, 7.0, 1.0, 0.0],
    "2028E": [40.0, 32.0, 20.0, 7.0, 1.0],
    "2029E": [30.0, 30.0, 27.2, 12.0, 0.8],
}
ADDON = [0, 5, 10, 15, 20]          # BP，冻结值

# 规模：设计假设
CUST = [300_000, 650_000, 1_000_000]
AVG_BAL = [26_000, 29_000, 32_000]
DAILY_RATIO = [0.60, 0.77, 0.83]     # 日均/期末

# RB 占比：设计假设（核心待验证参数）
RB_RATIO = [0.65, 0.58, 0.55]

# 中收：设计假设（已下调：产品不激励交叉销售）
MID_CONV = [0.10, 0.14, 0.18]
MID_FEE = [220, 250, 280]

# 成本
MKT = [24_000_000, 23_000_000, 24_000_000]   # 获客+品牌+渠道，全额入表
NEW_CUST = [300_000, 350_000, 350_000]
IT_ONEOFF = 12_000_000                       # 首年全额费用化，不摊销
SYS_MAINT = 2_000_000                        # 系统维护/年
OPEX_PER = 3.5                               # 单客年运营
EFFECTIVE_RATE = 0.729                       # 3 步开户漏斗 0.9^3

SCEN = {
    "悲观": dict(cust=0.80, rb=-0.10, mid=0.50, mkt=1.30, tier=0.80),
    "基准": dict(cust=1.00, rb=0.00, mid=1.00, mkt=1.00, tier=1.00),
    "乐观": dict(cust=1.15, rb=0.10, mid=1.30, mkt=0.90, tier=1.20),
}


def wavg(d, table):
    return sum(d[k] * table[k] for k in d)


def tier_w(rb_shift_tier):
    """返回各年等级占比与加权加点（BP）"""
    out = {}
    for y in Y:
        d = list(DIST[y])
        for i in (2, 3, 4):                   # V3/V4/V5 随情景缩放
            d[i] *= rb_shift_tier
        s = sum(d)
        d = [x / s * 100 for x in d]
        out[y] = (d, sum(p * a for p, a in zip(d, ADDON)) / 100.0)   # BP
    return out


def run(name):
    sc = SCEN[name]
    tiers = tier_w(sc["tier"])
    rows = []
    for i, y in enumerate(Y):
        cust = CUST[i] * sc["cust"]
        end_bal = cust * AVG_BAL[i]
        daily = end_bal * DAILY_RATIO[i]
        rb_ratio = max(0.05, RB_RATIO[i] + sc["rb"])
        rb = daily * rb_ratio

        r_w = wavg(MIX[y], RATE)
        f_w = wavg(MIX[y], FTP)
        addon_w = tiers[y][1] / 1e4          # BP -> 小数

        ftp_inc = daily * f_w
        listed_int = daily * r_w
        addon_int = rb * addon_w
        nii = ftp_inc - listed_int - addon_int

        avg_cust = ((0.0 if i == 0 else CUST[i - 1] * sc["cust"]) + cust) / 2
        mid = avg_cust * MID_CONV[i] * sc["mid"] * MID_FEE[i]

        mkt = MKT[i] * sc["mkt"]
        opex = cust * OPEX_PER
        it = IT_ONEOFF if i == 0 else 0
        sysc = SYS_MAINT
        net = nii + mid - mkt - opex - it - sysc

        rows.append(dict(period=y, cust=cust, end_bal=end_bal, daily=daily,
                         rb=rb, rb_ratio=rb_ratio, rate_w=r_w, ftp_w=f_w,
                         addon_w=addon_w * 1e4, ftp_inc=ftp_inc,
                         listed_int=listed_int, addon_int=addon_int, nii=nii,
                         mid=mid, avg_cust=avg_cust, mkt=mkt, opex=opex,
                         it=it, sysc=sysc, net=net, dist=tiers[y][0]))
    return rows


DATA = {k: run(k) for k in SCEN}
CUM = {k: sum(r["net"] for r in v) for k, v in DATA.items()}

# ---------------------------------------------------------------- 盈亏平衡（稳态=第 3 年参数）
def unit_econ(r):
    daily_per = AVG_BAL[2] * DAILY_RATIO[2]
    spread = r["ftp_w"] - r["rate_w"]
    addon_cost = daily_per * r["rb_ratio"] * r["addon_w"] / 1e4
    mid_per = MID_CONV[2] * MID_FEE[2]
    return daily_per * spread - addon_cost + mid_per - OPEX_PER


def breakeven(r):
    m = unit_econ(r)
    fixed = 6_000_000 + 4_500_000 + SYS_MAINT      # 品牌+渠道 + 系统
    churn_cac = 0.12 * (MKT[0] / NEW_CUST[0])
    n = fixed / (m - churn_cac)
    return dict(margin=m, fixed=fixed, n=n,
                bal=n * AVG_BAL[2], daily_bal=n * AVG_BAL[2] * DAILY_RATIO[2],
                rb=n * AVG_BAL[2] * DAILY_RATIO[2] * RB_RATIO[2])


BE = {k: breakeven(DATA[k][2]) for k in SCEN}

# ---------------------------------------------------------------- 敏感性（第 3 年基准）
b3 = DATA["基准"][2]


def y3(rb_ratio=None, spread_shift=0.0, mid_mult=1.0, tier_mult=1.0, mix_3y=None):
    rb_r = b3["rb_ratio"] if rb_ratio is None else rb_ratio
    mix = dict(MIX["2029E"]) if mix_3y is None else mix_3y
    r_w = wavg(mix, RATE)
    f_w = wavg(mix, FTP)
    daily = b3["daily"]
    tier_bp = b3["addon_w"] * tier_mult
    addon = daily * rb_r * tier_bp / 1e4
    nii = daily * ((f_w - r_w) + spread_shift) - addon
    mid = b3["mid"] * mid_mult
    return nii + mid - b3["mkt"] - b3["opex"] - b3["sysc"]


MIX3 = dict(MIX["2029E"])
M3_SHIFT = dict(MIX3)
M3_SHIFT["3年"] += 0.10
M3_SHIFT["1年"] -= 0.10

SENS = [
    ("FTP ±20BP", y3(spread_shift=0.0020), y3(spread_shift=-0.0020)),
    ("中收转化 ±30%", y3(mid_mult=1.3), y3(mid_mult=0.7)),
    ("3 年期占比 ±10pp", y3(mix_3y=M3_SHIFT), y3(mix_3y=MIX3)),
    ("等级分布 V3–V5 占比 ±20%", y3(tier_mult=1.2), y3(tier_mult=0.8)),
    ("RB 占比 ±10pp", y3(rb_ratio=RB_RATIO[2] + 0.10), y3(rb_ratio=RB_RATIO[2] - 0.10)),
]
SENS = sorted([(n, h - b3["net"], l - b3["net"]) for n, h, l in SENS],
              key=lambda x: -(abs(x[1]) + abs(x[2])))

# ---------------------------------------------------------------- 输出
def _clean(r):
    out = {}
    for kk, vv in r.items():
        if isinstance(vv, list):
            out[kk] = vv
        elif isinstance(vv, str):
            out[kk] = vv
        else:
            out[kk] = float(vv)
    return out


res = dict(scen={k: [_clean(r) for r in v] for k, v in DATA.items()},
           cum=CUM, be=BE, sens=SENS)
with open(BASE / "audit_results.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)

print("=== 三情景（万元）===")
for k in ("悲观", "基准", "乐观"):
    print(f"{k}: " + " | ".join(
        f"{r['period']} 余额{r['end_bal']/1e8:6.1f}亿 日均{r['daily']/1e8:6.1f}亿 "
        f"RB{r['rb_ratio']*100:4.0f}% 加点{r['addon_w']:.2f}BP 净{r['net']/1e4:8.0f}"
        for r in DATA[k]))

print("\n=== 基准明细（万元）===")
for r in DATA["基准"]:
    print(f"{r['period']}: 挂牌利差{r['ftp_inc']/1e4:9.0f} 挂牌息{r['listed_int']/1e4:9.0f} "
          f"加点息{r['addon_int']/1e4:7.0f} 净息差{r['nii']/1e4:9.0f} 中收{r['mid']/1e4:7.0f} "
          f"营销{r['mkt']/1e4:7.0f} 运营{r['opex']/1e4:6.0f} IT{r['it']/1e4:6.0f} 净{r['net']/1e4:9.0f}")

print("\n=== 每万元日均净贡献 ===")
for k in ("悲观", "基准", "乐观"):
    r = DATA[k][2]
    print(f"{k}: 利差{(r['ftp_w']-r['rate_w'])*1e4:.1f}BP 加点{r['addon_w']*r['rb_ratio']:.2f}BP "
          f"净利差{(r['ftp_w']-r['rate_w']-r['addon_w']/1e4*r['rb_ratio'])*1e4:.1f}BP")

print("\n=== 盈亏平衡（稳态）===")
for k in SCEN:
    b = BE[k]
    print(f"{k}: 单户年贡献{b['margin']:.0f}元 固定成本{b['fixed']/1e4:.0f}万 "
          f"客户{b['n']/1e4:.1f}万 余额{b['bal']/1e8:.1f}亿 日均{b['daily_bal']/1e8:.1f}亿")

print("\n=== 敏感性（第 3 年基准 %.0f 万）===" % (b3["net"] / 1e4))
for n, h, l in SENS:
    print(f"{n}: 参数上升侧{h/1e4:+.0f} 参数下降侧{l/1e4:+.0f}")

print("\n=== 单位经济（第 3 年基准，元/户/年）===")
r = b3
dpc = AVG_BAL[2] * DAILY_RATIO[2]
print(f"日均户均 {dpc:,.0f} 利差 {(r['ftp_w']-r['rate_w'])*1e4:.1f}BP -> {dpc*(r['ftp_w']-r['rate_w']):.0f}元")
print(f"加点成本 {dpc*r['rb_ratio']*r['addon_w']/1e4:.0f}元；中收 {MID_CONV[2]*MID_FEE[2]:.0f}元；运营 {OPEX_PER}元")
print(f"单户年净贡献 {unit_econ(r):.0f}元")
eff_cac = MKT[0] / NEW_CUST[0] / EFFECTIVE_RATE
print(f"CAC 名义 {MKT[0]/NEW_CUST[0]:.0f}元，有效 {eff_cac:.0f}元")
eff_years = sum((1 - 0.12) ** t for t in range(1, 6))
ltv = unit_econ(r) * eff_years
print(f"等效留存 {eff_years:.2f}年，LTV {ltv:.0f}元，LTV/CAC {ltv/eff_cac:.1f}")
