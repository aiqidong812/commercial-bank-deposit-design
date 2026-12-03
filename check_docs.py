# -*- coding: utf-8 -*-
"""Word / PPT / JSON 三方一致性核对。"""
import json
import re
from pathlib import Path

from docx import Document
from pptx import Presentation

BASE = Path(__file__).resolve().parent.parent
R = json.loads((BASE / "model" / "audit_results.json").read_text(encoding="utf-8"))
B, P, O = R["scen"]["基准"], R["scen"]["悲观"], R["scen"]["乐观"]
BE = R["be"]["基准"]

doc = Document(BASE / "doc" / "同心存_储蓄存款产品设计方案.docx")
dtxt = "\n".join(p.text for p in doc.paragraphs)
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            dtxt += "\n" + c.text

ppt_path = BASE / "ppt" / "同心存_答辩汇报_v3.pptx"
if not ppt_path.exists():
    ppt_path = BASE / "ppt" / "同心存_答辩汇报.pptx"
prs = Presentation(ppt_path)
ptxt = []
for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame:
            ptxt.append(sh.text_frame.text)
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    ptxt.append(c.text)
    if s.has_notes_slide:
        ptxt.append(s.notes_slide.notes_text_frame.text)
ptxt = "\n".join(ptxt)

kw = lambda x: f"{x/1e4:,.0f}"

new_vals = {
    "首年净贡献 −251": kw(B[0]["net"]),
    "第三年 17,915": kw(B[2]["net"]),
    "累计 26,168": kw(R["cum"]["基准"]),
    "悲观累计 14,830": kw(R["cum"]["悲观"]),
    "乐观累计 33,852": kw(R["cum"]["乐观"]),
    "加点成本 903": kw(B[2]["addon_int"]),
    "加权加点 6.18": f"{B[2]['addon_w']:.2f}",
    "平衡客户 6.1": f"{BE['n']/1e4:.1f}",
    "平衡余额 19.6": f"{BE['bal']/1e8:.1f}",
    "FTP 敏感性 5,312": f"{abs(R['sens'][0][1])/1e4:,.0f}",
}

old_vals = ["926", "1,121", "25 倍", "11.9", "8.3BP", "32BP", "1.42%", "8.3 BP"]

print("=== 关键数字出现情况 ===")
ok = True
for name, v in new_vals.items():
    d, p = v in dtxt, v in ptxt
    flag = "OK" if (d or p) else "MISS"
    if not (d and p):
        flag = "PARTIAL" if (d or p) else "MISS"
    if flag == "MISS":
        ok = False
    print(f"{flag:8} {name:20} Word={d} PPT={p}")

print("\n=== 旧数字残留检查 ===")
for v in old_vals:
    d, p = v in dtxt, v in ptxt
    if d or p:
        print(f"RESIDUE  {v:8} Word={d} PPT={p}")
        ok = False
print("（无输出即表示未发现残留）")

print("\n=== 单元一致性抽查 ===")
# Word 表内：期末余额×日均比 ≈ 日均
for i, y in enumerate(["2027E", "2028E", "2029E"]):
    chk = abs(B[i]["daily"] / B[i]["end_bal"] - [0.60, 0.77, 0.83][i]) < 1e-6
    print(f"  日均/期末 {y}: {'OK' if chk else 'FAIL'}")
# RB = 日均 × 占比
for i in range(3):
    chk = abs(B[i]["rb"] / B[i]["daily"] - B[i]["rb_ratio"]) < 1e-9
    print(f"  RB/日均 {i+1}: {'OK' if chk else 'FAIL'}")
# 净贡献 = 净利息 + 中收 − 成本
for i in range(3):
    calc = B[i]["nii"] + B[i]["mid"] - B[i]["mkt"] - B[i]["opex"] - B[i]["it"] - B[i]["sysc"]
    print(f"  净贡献构成 {i+1}: {'OK' if abs(calc-B[i]['net'])<1 else 'FAIL'}")

print("\n总体:", "通过" if ok else "存在问题")
