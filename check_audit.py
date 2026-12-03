# -*- coding: utf-8 -*-
"""对 audit_results.json 做勾稽核对：合计、组成、单位、正文数字一致性。"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
d = json.loads((BASE / "model" / "audit_results.json").read_text(encoding="utf-8"))
sc = d["scen"]
ok = []


def chk(name, cond, detail=""):
    ok.append((name, bool(cond), detail))


# 1 三年累计 = 各年之和
for k in sc:
    s = sum(r["net"] for r in sc[k])
    chk(f"{k}·三年累计", abs(s - d["cum"][k]) < 1, f"{s/1e4:,.0f} 万")

# 2 净贡献 = 各科目加减
for k in sc:
    for r in sc[k]:
        calc = r["nii"] + r["mid"] - r["mkt"] - r["opex"] - r["it"] - r["sysc"]
        chk(f"{k}{r['period']}·净贡献构成", abs(calc - r["net"]) < 1, f"{calc/1e4:,.0f}")

# 3 净利息 = FTP − 挂牌 − 加点
for k in sc:
    for r in sc[k]:
        calc = r["ftp_inc"] - r["listed_int"] - r["addon_int"]
        chk(f"{k}{r['period']}·净利息构成", abs(calc - r["nii"]) < 1)

# 4 RB ≤ 日均
for k in sc:
    for r in sc[k]:
        chk(f"{k}{r['period']}·RB≤日均", r["rb"] <= r["daily"] + 1)

# 5 加点利息 = RB × 加权加点
for k in sc:
    for r in sc[k]:
        calc = r["rb"] * r["addon_w"] / 1e4
        chk(f"{k}{r['period']}·加点=RB×加点率", abs(calc - r["addon_int"]) < 1)

# 6 加权加点 ≤ 20BP（最高档不等于平均档）
for k in sc:
    for r in sc[k]:
        chk(f"{k}{r['period']}·加权加点≤20BP", r["addon_w"] <= 20.0, f"{r['addon_w']:.2f}BP")

# 7 正文引用数字
b = sc["基准"]
chk("正文·第三年净贡献 17,915", abs(b[2]["net"] / 1e4 - 17915) < 1)
chk("正文·首年 −251", abs(b[0]["net"] / 1e4 + 251) < 1)
chk("正文·三年累计 26,168", abs(d["cum"]["基准"] / 1e4 - 26168) < 1)
chk("正文·加点成本 903 万", abs(b[2]["addon_int"] / 1e4 - 903) < 1)
chk("正文·加权加点 6.18BP", abs(b[2]["addon_w"] - 6.18) < 0.01)
chk("正文·FTP 敏感性 5,312 万", abs(b[2]["daily"] * 0.002 / 1e4 - 5312) < 1)
chk("正文·V5 覆盖率 0.8%", abs(b[2]["dist"][4] - 0.8) < 0.01, f"{b[2]['dist'][4]:.1f}%")

# 8 等级占比合计 100%
for k in sc:
    for r in sc[k]:
        chk(f"{k}{r['period']}·等级占比=100%", abs(sum(r["dist"]) - 100) < 0.01)

# 9 盈亏平衡客户数
for k in sc:
    e = d["be"][k]
    chk(f"{k}·平衡点余额=客户×户均", abs(e["bal"] - e["n"] * 32000) < 1)

bad = [x for x in ok if not x[1]]
print(f"核对项 {len(ok)} 条，通过 {len(ok)-len(bad)} 条，失败 {len(bad)} 条")
for n, c, detail in bad:
    print("  FAIL", n, detail)
print("\n关键值：")
for k in ("悲观", "基准", "乐观"):
    print(f"  {k}: " + " / ".join(f"{r['net']/1e4:,.0f}" for r in sc[k])
          + f" | 累计 {d['cum'][k]/1e4:,.0f} 万 | 平衡 {d['be'][k]['n']/1e4:.1f} 万户")
