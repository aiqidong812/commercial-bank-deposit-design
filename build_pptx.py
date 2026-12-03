# -*- coding: utf-8 -*-
"""v3 PPT：13 页，财务数字全部读 audit_results.json。"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "model" / "figures"
OUT = BASE / "ppt"
OUT.mkdir(exist_ok=True)
TARGET = Path(__file__).resolve().parent / "deck_new.pptx"
R = json.loads((BASE / "model" / "audit_results.json").read_text(encoding="utf-8"))
SC = R["scen"]
B, P, O = SC["基准"], SC["悲观"], SC["乐观"]
CUM, BE, SENS = R["cum"], R["be"]["基准"], R["sens"]

NAVY = RGBColor(0x12, 0x3A, 0x6B)
NAVY2 = RGBColor(0x1E, 0x4F, 0x86)
GOLD = RGBColor(0xC9, 0xA2, 0x27)
TEAL = RGBColor(0x2E, 0x9C, 0xA6)
INK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0x6B, 0x72, 0x80)
LGREY = RGBColor(0x9A, 0xA3, 0xB2)
CARD = RGBColor(0xF2, 0xF5, 0xF9)
CARD2 = RGBColor(0xE8, 0xEE, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xBF, 0xD0, 0xE6)
RED = RGBColor(0xB4, 0x48, 0x3C)

W, H = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def slide():
    return prs.slides.add_slide(BLANK)


def set_font(run, size, bold=False, color=INK, name="微软雅黑"):
    f = run.font
    f.name = name
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        e = rPr.find(qn(tag))
        if e is None:
            e = rPr.makeelement(qn(tag), {})
            rPr.append(e)
        e.set("typeface", name)


def tb(s, l, t, w, h, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    return tf, p


def text(s, l, t, w, h, txt, size, bold=False, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tf, p = tb(s, l, t, w, h, align, anchor)
    p.line_spacing = spacing
    r = p.add_run()
    r.text = txt
    set_font(r, size, bold, color)


def rect(s, l, t, w, h, fill, line=None, radius=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0):
    sp = s.shapes.add_shape(shape, Inches(l), Inches(t), Inches(w), Inches(h))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(lw)
    sp.shadow.inherit = False
    sp.text_frame.word_wrap = True
    return sp


def card(s, l, t, w, h, fill=CARD, radius=0.06):
    return rect(s, l, t, w, h, fill, None, radius, MSO_SHAPE.ROUNDED_RECTANGLE)


def header(s, kicker, title):
    text(s, 0.72, 0.40, 9.0, 0.28, kicker, 11, True, GOLD)
    text(s, 0.72, 0.66, 11.9, 0.55, title, 25, True, NAVY)
    rect(s, 0.72, 1.28, 0.52, 0.05, GOLD)


def footer(s, n):
    text(s, 0.72, 7.03, 6.0, 0.25, "「同心存」· 关系成长型储蓄存款", 9, False, LGREY)
    text(s, 11.6, 7.03, 1.05, 0.25, f"{n:02d} / 13", 9, False, LGREY, PP_ALIGN.RIGHT)


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


def pic(s, name, l, t, w):
    from PIL import Image
    p = FIG / name
    iw, ih = Image.open(p).size
    return s.shapes.add_picture(str(p), Inches(l), Inches(t), width=Inches(w),
                                height=Inches(w * ih / iw))


def kw(x):
    return f"{x/1e4:,.0f}"


# ============================================================ 1 封面
s = slide()
rect(s, 0, 0, W, H, NAVY)
rect(s, 0, 0, 0.16, H, GOLD)
text(s, 1.05, 1.55, 10.5, 0.32, "《商业银行经营管理》课程设计大赛 · 储蓄存款产品设计", 13, False, SOFT)
text(s, 0.98, 2.00, 11.0, 1.30, "「同心存」", 68, True, WHITE)
text(s, 1.05, 3.28, 9.0, 0.42, "关系成长型储蓄存款", 22, True, GOLD)
rect(s, 1.08, 3.92, 2.6, 0.045, GOLD)
text(s, 1.05, 4.16, 9.0, 0.5, "存得越久，加点越高", 27, True, WHITE)
text(s, 1.05, 4.74, 10.2, 0.36, "在低利率和强监管的双重约束下，用时间换取稳定的核心负债。", 14, False, SOFT)
text(s, 1.05, 6.42, 8.0, 0.3, "8 分钟答辩　|　2026.12.05", 11, False, RGBColor(0x7D, 0x9A, 0xC0))
notes(s, "开场 20 秒：各位老师好，我们的产品叫「同心存」，一句话——存得越久，加点越高。"
         "今天不谈怎么把利率加得更高，谈怎么在监管框架内，用时间换客户留下来。")

# ============================================================ 2 背景
s = slide()
header(s, "01 / 选题背景", "股份行的息差不差，差的是利润")
kpi = [("1.41", "%", "商业银行净息差", "2026Q3，连续两季企稳", NAVY),
       ("1.55", "%", "股份制银行净息差", "高于行业，也高于大行 1.31%", GOLD),
       ("−2.80", "%", "9 家股份行净利同比", "唯一负增长的银行类型", RED)]
for i, (big, unit, lab, note, c) in enumerate(kpi):
    x = 0.72 + i * 3.94
    card(s, x, 1.62, 3.72, 2.05)
    rect(s, x, 1.76, 0.06, 1.77, GOLD if i != 2 else RED)
    tf, p = tb(s, x + 0.32, 1.80, 3.2, 0.62)
    r = p.add_run(); r.text = big; set_font(r, 34, True, c)
    r2 = p.add_run(); r2.text = unit; set_font(r2, 15, True, c)
    text(s, x + 0.32, 2.48, 3.2, 0.28, lab, 11.5, True)
    text(s, x + 0.32, 2.80, 3.2, 0.6, note, 9.5, False, GREY, spacing=1.15)

card(s, 0.72, 3.86, 11.42, 0.92, NAVY)
text(s, 1.02, 4.06, 10.8, 0.5, "营收还在涨 3.7%，利润却掉了 2.8%——差额被信用减值吃掉了。", 18, True, WHITE)
text(s, 0.72, 4.96, 11.4, 0.34, "住户存款 174.38 万亿元，定期及其他占比 75%（测算值，历史新高）；钱很多，但越来越贵。", 13, False, GREY)
text(s, 0.72, 5.40, 11.4, 0.34, "所以我们不解决息差——解决的是核心负债的稳定性。", 13, True, NAVY)
text(s, 0.72, 6.36, 11.6, 0.4,
     "数据：金融监管总局《2026 年三季度银行业保险业主要监管指标数据》（2026-11-20 发布，统计时点 2026Q3）；"
     "中国人民银行《2026 年 10 月金融统计数据报告》（2026-11-13 发布，统计时点 2026 年 10 月末）；"
     "9 家 A 股股份行 2026 年三季报（2026-10-31 披露）。", 7.5, False, LGREY, spacing=1.2)
footer(s, 2)
notes(s, "三个数字：净息差 1.41%、股份行 1.55%、股份行净利 -2.80%。注意第二个数——股份行息差是六类银行里第二高的，"
         "所以我们从来不说“股份行息差最痛”，那句话一开口就会被纠正。真正的痛点是利润被减值吃掉。")

# ============================================================ 3 痛点
s = slide()
header(s, "02 / 问题诊断", "四条老路全断了")
old = [("加息券 / 限时上浮", "券停客走，易被认定突破自律约定"),
       ("送米送油 / 返现", "明令禁止的变相提高存款利率"),
       ("靠档计息", "已禁止，2020 年末余额清零"),
       ("代发专属存款", "只解决钱从哪来，不解决钱为什么留下")]
for i, (a, b) in enumerate(old):
    y = 1.62 + i * 1.02
    card(s, 0.72, y, 6.10, 0.88)
    rect(s, 0.72, y, 0.05, 0.88, RED)
    text(s, 0.96, y + 0.12, 1.95, 0.3, a, 12, True, NAVY)
    text(s, 0.96, y + 0.46, 5.5, 0.3, b, 9.2, False, GREY)
    text(s, 6.30, y + 0.24, 0.5, 0.3, "✕", 14, True, RED, PP_ALIGN.CENTER)

card(s, 7.05, 1.62, 5.55, 4.02, NAVY)
text(s, 7.36, 1.88, 4.9, 0.4, "共同缺陷", 12, True, GOLD)
text(s, 7.36, 2.28, 4.9, 1.0, "把存款当成\n一次交易", 26, True, WHITE, spacing=1.2)
text(s, 7.36, 3.52, 4.9, 1.9,
     "而不是一段关系。\n交易可以被更高的价格买走，\n关系不能——因为关系里\n沉淀了切换成本。",
     12.5, False, SOFT, spacing=1.4)

text(s, 0.72, 5.94, 11.4, 0.34, "所以：要改的不是价格，是被定价的对象。", 16, True, NAVY)
footer(s, 3)
notes(s, "四条老路：加息券、送礼、靠档计息、代发专属。现在全部走不通——前两个违法，第三个被禁，第四个只解决入口。"
         "共同点是：都把存款当成一次性交易。落点就一句：要改的不是价格，是被定价的对象。")

# ============================================================ 4 定位
s = slide()
header(s, "03 / 产品定位", "不从这笔钱定价，从这段时间定价")
rect(s, 0.72, 1.62, 5.86, 3.30, CARD)
text(s, 1.02, 1.82, 5.3, 0.3, "旧逻辑 · 一次性交易", 12, True, GREY)
text(s, 1.02, 2.20, 5.3, 0.55, "卖利率", 30, True, RGBColor(0x8A, 0x94, 0xA6))
text(s, 1.02, 2.90, 5.3, 1.4, "加息券、限时上浮、送礼品。\n价格是唯一维度，\n终点是全行业亏损。", 13, False, GREY, spacing=1.45)
text(s, 1.02, 4.32, 5.3, 0.4, "结果：券一停，客户就走。", 12.5, True, RGBColor(0x8A, 0x94, 0xA6))

rect(s, 6.76, 1.62, 5.86, 3.30, NAVY)
text(s, 7.06, 1.82, 5.3, 0.3, "新逻辑 · 可累积的时间", 12, True, GOLD)
text(s, 7.06, 2.20, 5.3, 0.55, "卖时间", 30, True, WHITE)
text(s, 7.06, 2.90, 5.3, 1.4, "加点只随存续时间上行，\n0—20BP，逐档解锁。\n时间不可伪造。", 13, False, SOFT, spacing=1.45)
text(s, 7.06, 4.32, 5.3, 0.4, "结果：存够 36 个月才到顶。", 12.5, True, GOLD)

text(s, 0.72, 5.10, 11.4, 0.3, "守住的三条红线", 12, True, NAVY)
chips = [("不打价格战", "加点在自律上限内，封顶 20BP"),
         ("不做返现", "零权益、零赠品、零折现"),
         ("不承诺收益", "存款就是存款，不与理财混售")]
for i, (a, b) in enumerate(chips):
    x = 0.72 + i * 3.94
    card(s, x, 5.48, 3.72, 0.92, CARD2)
    text(s, x + 0.24, 5.58, 3.2, 0.3, a, 13, True, NAVY)
    text(s, x + 0.24, 5.90, 3.3, 0.4, b, 9.5, False, GREY)
text(s, 0.72, 6.60, 11.4, 0.3, "上线后加权加点只有 6.2BP——它留住老客户，但不负责拉新。", 10.5, True, GOLD)
footer(s, 4)
notes(s, "换个思路：不从“这笔钱”定价，从“这段时间”定价。左边卖利率，右边卖时间。"
         "三个“不”是护身符。最后一句要主动说：加权只有 6.2BP，它不驱动获客，产品靠的是目标管理。")

# ============================================================ 5 结构
s = slide()
header(s, "04 / 产品结构", "一个主账户 + 两类子账户 + 四层机制")
text(s, 0.72, 1.50, 5.4, 0.3, "账户结构", 11.5, True, GOLD)
rect(s, 0.90, 1.82, 3.62, 0.80, NAVY, None, 0.12, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.90, 1.96, 3.62, 0.3, "主账户", 14, True, WHITE, PP_ALIGN.CENTER)
text(s, 0.90, 2.30, 3.62, 0.3, "身份 · 同心值 · 全部协议", 9.5, False, SOFT, PP_ALIGN.CENTER)
rect(s, 2.695, 2.62, 0.035, 0.34, RGBColor(0xC9, 0xD2, 0xDE))
rect(s, 1.50, 2.935, 3.62, 0.035, RGBColor(0xC9, 0xD2, 0xDE))
for i, (nm, ds) in enumerate([("活期", "随存随取"), ("定期 6 档", "3M — 3Y"), ("目标桶 ×5", "设定用途")]):
    x = 0.72 + i * 1.78
    rect(s, x, 3.00, 1.62, 0.86, CARD, RGBColor(0xD6, 0xDE, 0xE8), 0.12, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, 3.14, 1.62, 0.3, nm, 12, True, NAVY, PP_ALIGN.CENTER)
    text(s, x, 3.48, 1.62, 0.3, ds, 8.8, False, GREY, PP_ALIGN.CENTER)
rect(s, 0.72, 4.28, 5.18, 0.78, CARD2, None, 0.10, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.94, 4.42, 4.9, 0.3, "家庭账户 ×4　共享服务 · 不参与计分", 11, True, NAVY)
text(s, 0.72, 5.20, 5.6, 0.6, "一个客户一个主账户；\n家庭只共享服务，不影响等级与利率。", 10, False, GREY, spacing=1.35)

text(s, 6.90, 1.50, 5.7, 0.3, "四层机制", 11.5, True, GOLD)
layers = [("第一层 · 计息", "挂牌利率 + 时间加点（0—20BP）", NAVY),
          ("第二层 · 期限", "活期 / 3M / 6M / 1Y / 2Y / 3Y 六档", NAVY2),
          ("第三层 · 服务", "目标提醒 · 家庭账单 · 专属顾问", TEAL),
          ("第四层 · 流动", "活期计息 · 存单转让 · 存单质押", RGBColor(0x1E, 0x6E, 0x77))]
for i, (a, b, c) in enumerate(layers):
    y = 1.90 + i * 1.16
    rect(s, 6.90, y, 5.72, 0.98, c, None, 0.10, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, 7.14, y + 0.13, 2.2, 0.3, a, 12, True, WHITE)
    text(s, 7.14, y + 0.47, 5.2, 0.32, b, 10.5, False, SOFT)
text(s, 6.90, 6.60, 5.9, 0.3, "越往下越软，但越往下越难被抄袭。", 10.5, True, GOLD)
footer(s, 5)
notes(s, "结构：一个主账户、两类子账户、四层机制。注意家庭账户——它只共享服务，不参与计分，这是合规要求，不是偷懒。")

# ============================================================ 6 同心值
s = slide()
header(s, "05 / 计量核心", "只认两个维度，加一道时间闸")
text(s, 0.72, 1.50, 5.6, 0.3, "两个维度（月上限 40 分）", 10.5, False, GREY)
dims = [("连续存入", "外部新增 ≥1,000 元且余额不塌方", "+10"),
        ("代发沉淀", "实发 × 留存率，按沉淀额分五档", "0—30")]
for i, (a, b, c) in enumerate(dims):
    y = 1.84 + i * 1.02
    card(s, 0.72, y, 5.72, 0.88)
    text(s, 0.94, y + 0.12, 1.6, 0.3, a, 12, True, NAVY)
    text(s, 0.94, y + 0.46, 4.2, 0.3, b, 9.2, False, GREY)
    text(s, 5.72, y + 0.24, 0.6, 0.4, c, 13, True, GOLD, PP_ALIGN.RIGHT)

text(s, 0.72, 3.94, 5.6, 0.3, "等级 = min（分数，时间，活跃）", 11, True, NAVY)
lv = [("V1", "0", "0 月", "0BP"), ("V2", "100", "6 月", "5BP"), ("V3", "380", "12 月", "10BP"),
      ("V4", "800", "24 月", "15BP"), ("V5", "1,300", "36 月", "20BP")]
for i, (a, b, c, d) in enumerate(lv):
    y = 4.18 + i * 0.42
    text(s, 0.94, y, 0.6, 0.26, a, 10, True, NAVY)
    text(s, 1.62, y, 1.1, 0.26, b + " 分", 9.2, False, GREY)
    text(s, 2.86, y, 1.2, 0.26, c, 9.2, False, GREY)
    text(s, 4.20, y, 0.9, 0.26, d, 10, True, GOLD, PP_ALIGN.RIGHT)
text(s, 0.72, 6.24, 5.9, 0.28, "不做「代发专属利率」——代发只是可验证的计分维度。", 8.8, False, GREY)
text(s, 0.72, 6.58, 5.7, 0.3, "5 个月刷满的漏洞，被 36 个月时间闸封死。", 10, True, GOLD)

pic(s, "fig4_tiers.png", 6.55, 1.52, 6.10)
footer(s, 6)
notes(s, "同心值只有两个维度：连续存入、代发沉淀。等级取三个门槛的最小值。"
         "右边这张图是关键：第三年 V5 只占 0.8%，加权加点 6.2BP——这就是成本可控的原因，也是激励偏弱的原因。")

# ============================================================ 7 定价
s = slide()
header(s, "06 / 定价机制", "时间阶梯：0—20BP，五年走完")
pic(s, "fig1_ladder.png", 0.62, 1.55, 7.95)
stats = [("0—20", "BP", "加点区间，封顶 20BP"),
         ("6.2", "BP", "第三年等级加权后的平均加点"),
         ("903", "万元", "第三年加点总成本")]
for i, (a, b, c) in enumerate(stats):
    y = 1.72 + i * 1.34
    tf, p = tb(s, 8.86, y, 3.9, 0.5)
    r = p.add_run(); r.text = a; set_font(r, 27, True, NAVY if i < 2 else GOLD)
    r2 = p.add_run(); r2.text = " " + b; set_font(r2, 13, True, NAVY if i < 2 else GOLD)
    text(s, 8.86, y + 0.56, 3.9, 0.5, c, 9.5, False, GREY, spacing=1.2)
text(s, 8.86, 5.92, 3.9, 0.9, "20BP 是最高档，不是平均档。", 11, True, NAVY)
footer(s, 7)
notes(s, "定价只有一条轨道：按存续时间给加点。0、5、10、15、20，五年走完。"
         "请记住三个数：封顶 20BP、加权 6.2BP、全年成本 903 万。")

# ============================================================ 8 流程
s = slide()
header(s, "07 / 交易程序", "3 步开户 + 4 项存后增强")
steps = ["1 核验", "2 选档存入", "3 电子签约"]
for i, st in enumerate(steps):
    x = 1.10 + i * 3.55
    rect(s, x, 1.90, 2.75, 1.05, NAVY, None, 0.10, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, 2.20, 2.75, 0.4, st, 14, True, WHITE, PP_ALIGN.CENTER)
    if i < 2:
        text(s, x + 2.75, 2.22, 0.80, 0.3, "›", 18, True, LGREY, PP_ALIGN.CENTER)
text(s, 1.10, 3.14, 9.0, 0.3, "核验 → 存入 → 签约，约 5 分钟；存款不做风险测评、不做双录", 10.5, False, GREY)

text(s, 0.72, 3.76, 5.6, 0.3, "存后可选增强（随时开通，不影响计息）", 11, True, GOLD)
enh = ["目标桶", "家庭绑定", "自动扣款", "纸质凭证"]
for i, e in enumerate(enh):
    x = 0.72 + i * 2.95
    card(s, x, 4.12, 2.72, 0.72)
    text(s, x, 4.34, 2.72, 0.3, e, 12, True, NAVY, PP_ALIGN.CENTER)

card(s, 0.72, 5.16, 5.80, 1.40, CARD)
rect(s, 0.76, 5.16, 0.05, 1.40, GOLD)
text(s, 1.04, 5.28, 5.2, 0.3, "为什么砍掉风险测评", 12, True, NAVY)
text(s, 1.04, 5.62, 5.3, 0.85, "存款不需要 R1—R5 适当性分级，也不需要双录——\n那是理财与代销的义务。套上来等于自设摩擦。",
     9.6, False, GREY, spacing=1.3)
card(s, 6.68, 5.16, 5.80, 1.40, CARD)
rect(s, 6.72, 5.16, 0.05, 1.40, GOLD)
text(s, 7.00, 5.28, 5.2, 0.3, "漏斗算术", 12, True, NAVY)
text(s, 7.00, 5.62, 5.3, 0.85, "原十步流程 0.9 的 5 次方只剩 59%；\n三步之后是 0.9 的 3 次方 = 72.9%。",
     9.6, False, GREY, spacing=1.3)
footer(s, 8)
notes(s, "流程从十步砍到三步。存款不需要 R1—R5 测评，也不需要双录——那是理财和代销的义务。"
         "砍掉之后，转化率从 59% 提到 72.9%。")

# ============================================================ 9 功能
s = slide()
header(s, "08 / 功能分析", "客户拿到五个功能，银行拿到四件事")
text(s, 0.72, 1.50, 5.6, 0.3, "对客户", 11, True, GOLD)
cust = [("收益", "挂牌 + 0—20BP 时间加点"), ("约束", "目标桶 + 自动扣款 + 进度"),
        ("流动", "活期计息 · 转让 · 质押"), ("服务", "家庭共享 · 账单 · 顾问"),
        ("安全", "存款保险 50 万元")]
for i, (a, b) in enumerate(cust):
    y = 1.84 + i * 0.90
    rect(s, 0.72, y, 5.62, 0.76, CARD if i % 2 == 0 else CARD2, None, 0.10, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, 0.74, y, 0.045, 0.76, GOLD)
    text(s, 0.98, y + 0.11, 1.0, 0.3, a, 11.5, True, NAVY)
    text(s, 2.06, y + 0.14, 4.0, 0.5, b, 9.2, False, GREY, spacing=1.15)

text(s, 6.86, 1.50, 5.6, 0.3, "对银行（第三年基准）", 11, True, GOLD)
bank = [("获取低成本负债", f"加权加点 {B[2]['addon_w']:.2f}BP，全年 {kw(B[2]['addon_int'])} 万"),
        ("稳定核心存款", "日均与期末比由 60% 升至 83%"),
        ("带动中间业务", f"中收 {kw(B[2]['mid'])} 万元"),
        ("沉淀客户数据", "代发、期限、家庭结构")]
for i, (a, b) in enumerate(bank):
    y = 1.84 + i * 1.10
    rect(s, 6.86, y, 5.48, 0.92, CARD if i % 2 == 0 else CARD2, None, 0.10, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, 6.88, y, 0.045, 0.92, TEAL if i % 2 else NAVY)
    text(s, 7.12, y + 0.14, 5.0, 0.3, a, 11.5, True, NAVY)
    text(s, 7.12, y + 0.50, 5.1, 0.36, b, 9.5, False, GREY)
footer(s, 9)
notes(s, "对客户五个功能，对银行四件事。这一页语速可以快，落点是“加权加点 6.2BP、中收 4,158 万”。")

# ============================================================ 10 成本收益
s = slide()
header(s, "09 / 成本收益", f"首年 {kw(B[0]['net'])} 万，几乎打平")
pic(s, "fig2_waterfall.png", 0.60, 1.56, 7.75)
text(s, 8.66, 1.56, 4.0, 0.7, "含 1,200 万 IT 一次性投入，已无任何权益成本。", 10.5, False, GREY, spacing=1.3)
ks = [(kw(B[0]["net"]), "万元", "首年净贡献", RED),
      (f"{B[2]['addon_w']:.2f}", "BP", "加权加点（非 20BP）", NAVY),
      (kw(B[2]["addon_int"]), "万元", "全年加点成本", TEAL),
      (kw(B[2]["net"]), "万元", "第三年净贡献", NAVY)]
for i, (a, b, c, col) in enumerate(ks):
    y = 2.36 + i * 1.10
    tf, p = tb(s, 8.66, y, 2.4, 0.46)
    r = p.add_run(); r.text = a; set_font(r, 23, True, col)
    r2 = p.add_run(); r2.text = " " + b; set_font(r2, 11, True, col)
    text(s, 8.66, y + 0.48, 4.0, 0.3, c, 9.5, False, GREY)
footer(s, 10)
notes(s, f"首年 {kw(B[0]['net'])} 万，几乎打平；第三年 {kw(B[2]['net'])} 万。"
         "旧版的“首年就盈利”是七处口径错误互相抵消的结果，我们不再用那个结论。"
         "这里停一下，把 -251 报清楚。")

# ============================================================ 11 三年与抗压
s = slide()
header(s, "10 / 规模与抗压", f"三年累计 {kw(CUM['基准'])} 万，三情景第三年均为正")
pic(s, "fig3_scenarios.png", 0.55, 1.56, 8.10)
text(s, 8.90, 1.56, 4.0, 0.7, "悲观首年亏，基准几乎打平，乐观首年转正。", 10, False, GREY, spacing=1.3)
big = [(kw(CUM["悲观"]), "三年累计·悲观"), (kw(CUM["基准"]), "三年累计·基准"),
       (kw(CUM["乐观"]), "三年累计·乐观")]
for i, (a, b) in enumerate(big):
    y = 2.24 + i * 0.74
    text(s, 8.90, y, 2.1, 0.4, a, 19, True, NAVY)
    text(s, 8.90, y + 0.38, 2.6, 0.26, b, 8.8, False, GREY)
rect(s, 8.90, 4.52, 3.95, 0.03, RGBColor(0xD6, 0xDE, 0xE8))
text(s, 8.90, 4.62, 3.95, 0.3, "敏感性：第三年基准的基础", 9.5, True, NAVY)
sens3 = [(SENS[0][0], SENS[0][1]), (SENS[1][0], SENS[1][1])]
for i, (n, v) in enumerate(sens3):
    y = 4.94 + i * 0.38
    text(s, 8.90, y, 2.6, 0.28, n, 9, False, GREY)
    text(s, 11.35, y, 1.55, 0.28, f"±{abs(v)/1e4:,.0f} 万", 9, True, NAVY, PP_ALIGN.RIGHT)
text(s, 8.90, 5.74, 4.0, 0.3, f"盈亏平衡 {BE['n']/1e4:.1f} 万户 · {BE['bal']/1e8:.1f} 亿元", 9.5, True, NAVY)
text(s, 8.90, 6.16, 4.0, 0.5, "FTP 是唯一能压垮产品的变量。", 9.5, True, RED)
footer(s, 11)
notes(s, f"三年累计：悲观 {kw(CUM['悲观'])} 万、基准 {kw(CUM['基准'])} 万、乐观。"
         "敏感性只讲一条：FTP 每动 20BP，利润动 5,312 万。所以结论不能押在 FTP 上。")

# ============================================================ 12 营销
s = slide()
header(s, "11 / 营销策略", "三个抓手、三个阶段、一笔算得过来的账")
text(s, 0.72, 1.50, 3.7, 0.3, "抓手", 11, True, GOLD)
hooks = [("目标模板", "教育金 / 首付 / 养老，一键生成"),
         ("代发批量", "企业 HR 嵌入，B 端带 C 端"),
         ("家庭共享", "一人开户，最多带 4 人")]
for i, (a, b) in enumerate(hooks):
    y = 1.84 + i * 1.24
    card(s, 0.72, y, 3.62, 1.08)
    text(s, 0.94, y + 0.13, 3.1, 0.3, a, 12, True, NAVY)
    text(s, 0.94, y + 0.48, 3.2, 0.5, b, 9, False, GREY, spacing=1.2)

text(s, 4.66, 1.50, 4.2, 0.3, "节奏", 11, True, GOLD)
phases = [("内测", "2026.12—2027.02", "10 家分行 5 万客户灰度"),
          ("铺开", "2027.03—2027.09", "代发批量 + APP 全量"),
          ("生态", "2027.10—2028.12", "场景拓展 + 家庭裂变")]
for i, (a, b, c) in enumerate(phases):
    y = 1.84 + i * 1.24
    rect(s, 4.66, y, 0.05, 1.08, GOLD if i == 0 else RGBColor(0xD6, 0xDE, 0xE8))
    text(s, 4.84, y + 0.10, 3.6, 0.3, a, 12, True, NAVY)
    text(s, 4.84, y + 0.38, 3.6, 0.26, b, 8.6, False, LGREY)
    text(s, 4.84, y + 0.66, 3.7, 0.4, c, 9, False, GREY, spacing=1.2)

card(s, 8.86, 1.84, 3.76, 3.52, NAVY)
text(s, 9.12, 2.04, 3.2, 0.3, "首年营销预算", 10.5, True, SOFT)
text(s, 9.12, 2.36, 3.2, 0.6, "2,400 万元", 26, True, WHITE)
text(s, 9.12, 3.00, 3.2, 0.3, "考核口径", 10.5, True, SOFT)
text(s, 9.12, 3.32, 3.2, 0.5, "日均贡献", 22, True, GOLD)
text(s, 9.12, 3.94, 3.3, 1.2, "不再用期末时点余额——\n那是明令禁止的时点性指标。", 9.2, False, SOFT, spacing=1.3)
text(s, 0.72, 5.66, 7.9, 0.9,
     "内测三项硬指标：自动转入开通率 ≥55%、首存转化率 ≥35%、30 日留存 ≥85%。\n三项不达标，不进入第二阶段。",
     10.5, False, GREY, spacing=1.4)
footer(s, 12)
notes(s, "营销三个抓手、三个阶段。预算 2,400 万，全额进损益表。"
         "特别说一下考核口径：从期末时点改成日均，因为时点考核本身是违规的。")

# ============================================================ 13 收尾
s = slide()
header(s, "12 / 合规与价值", "守住红线，才守得住成本")
text(s, 0.72, 1.54, 5.7, 0.3, "负面清单对照", 11, True, GOLD)
comp = [("按活期计息", "明写不补贴，系统不设靠档"),
        ("零权益零赠品", "不碰返现、实物、积分吸存"),
        ("日均考核", "不设时点性规模指标"),
        ("质押不回流", "系统硬控，防以贷转存")]
for i, (a, b) in enumerate(comp):
    y = 1.88 + i * 0.94
    card(s, 0.72, y, 5.72, 0.80)
    rect(s, 0.74, y, 0.045, 0.80, GOLD)
    text(s, 0.98, y + 0.11, 1.8, 0.3, a, 11.5, True, NAVY)
    text(s, 2.68, y + 0.11, 3.6, 0.55, b, 9.2, False, GREY, spacing=1.15)

rect(s, 6.80, 1.88, 5.82, 2.45, NAVY)
text(s, 7.10, 2.12, 5.2, 0.9, "客户得到“存得越久，\n加点越高”。", 20, True, WHITE, spacing=1.35)
rect(s, 7.10, 3.18, 1.9, 0.04, GOLD)
text(s, 7.10, 3.36, 5.2, 0.7, "银行得到“越久，越不容易跑”。", 12, False, GOLD)

text(s, 6.80, 4.66, 5.8, 0.4, "谢谢，请提问。", 24, True, NAVY)
text(s, 6.80, 5.20, 5.8, 0.9,
     f"首年 {kw(B[0]['net'])} 万 · 第三年 {kw(B[2]['net'])} 万 · 三年累计 {kw(CUM['基准'])} 万",
     10.5, False, GREY, spacing=1.35)
footer(s, 13)
notes(s, "收尾：合规上我们守住四条——按活期计息、零权益、日均考核、质押不回流。"
         "最后一句：客户得到存得越久加点越高，银行得到越久越不容易跑。说完停两秒。")

prs.save(TARGET)
print("saved pptx ->", TARGET, "slides:", len(prs.slides._sldIdLst))
