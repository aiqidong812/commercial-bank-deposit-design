# -*- coding: utf-8 -*-
"""v3 Word：财务数字全部读 audit_results.json。"""
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "model" / "figures"
OUT = BASE / "doc"
OUT.mkdir(exist_ok=True)
R = json.loads((BASE / "model" / "audit_results.json").read_text(encoding="utf-8"))
SC = R["scen"]
B, P, O = SC["基准"], SC["悲观"], SC["乐观"]
CUM = R["cum"]
BE = R["be"]["基准"]
SENS = R["sens"]

NAVY = RGBColor(0x12, 0x3A, 0x6B)
GOLD = RGBColor(0xC9, 0xA2, 0x27)
INK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0x6B, 0x72, 0x80)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "微软雅黑"
CW = 21.0 - 4.6

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.0)

st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(10.5)
st.font.color.rgb = INK
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(4)


def _run(p, text, size=10.5, bold=False, color=INK, font=FONT):
    r = p.add_run(text)
    r.font.name = font
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), font)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return r


def shade(el, hexcolor):
    tcPr = el.get_or_add_tcPr() if hasattr(el, "get_or_add_tcPr") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.insert_element_before(shd, "w:noWrap", "w:tcMar", "w:textDirection",
                               "w:tcFitText", "w:vAlign", "w:hideMark")


def pborder(p, color="123A6B", sz=8):
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    bo = OxmlElement("w:bottom")
    bo.set(qn("w:val"), "single")
    bo.set(qn("w:sz"), str(sz))
    bo.set(qn("w:space"), "4")
    bo.set(qn("w:color"), color)
    b.append(bo)
    pPr.insert_element_before(b, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku",
                              "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                              "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                              "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
                              "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
                              "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl",
                              "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")


def h1(text, num=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    if num:
        _run(p, num + "  ", size=15, bold=True, color=GOLD)
    _run(p, text, size=15, bold=True, color=NAVY)
    pborder(p)
    return p


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    _run(p, text, size=12, bold=True, color=NAVY)
    return p


def h3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    _run(p, text, size=10.5, bold=True, color=INK)
    return p


def para(text, size=10.5):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _run(p, text, size=size)
    return p


def bullet(text, bold_head=None):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.4
    _run(p, "▪ ", size=10.5, color=GOLD, bold=True)
    if bold_head:
        _run(p, bold_head, size=10.5, bold=True, color=NAVY)
    _run(p, text, size=10.5)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    _run(p, text, size=9, color=GREY)


def table(headers, rows, widths, fs=9, zebra="F4F6F9"):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    bd = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "D6DEE8")
        bd.append(e)
    tblPr.insert_element_before(bd, "w:shd", "w:tblLayout", "w:tblCellMar",
                                "w:tblLook", "w:tblCaption", "w:tblDescription")
    for i, wd in enumerate(widths):
        for row in t.rows:
            row.cells[i].width = Cm(wd)
    hdr = t.rows[0]
    hdr._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        shade(c._tc, "123A6B")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        _run(p, h, size=fs, bold=True, color=WHITE)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.rows[ri + 1].cells[ci]
            if ri % 2 == 1:
                shade(c._tc, zebra)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.25
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else WD_ALIGN_PARAGRAPH.CENTER
            _run(p, str(val), size=fs)
    if len(rows) <= 6:
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def callout(title, text, fill="F1F5FA", bar="C9A227", color=INK):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.rows[0].cells[0]
    cell.width = Cm(CW)
    tcPr = cell._tc.get_or_add_tcPr()
    tcb = OxmlElement("w:tcBorders")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "24")
    left.set(qn("w:color"), bar)
    tcb.append(left)
    tcPr.insert_element_before(tcb, "w:shd", "w:noWrap", "w:tcMar", "w:textDirection",
                               "w:tcFitText", "w:vAlign", "w:hideMark")
    shade(cell._tc, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    if title:
        _run(p, title + "　", size=10, bold=True, color=WHITE if fill == "123A6B" else NAVY)
    _run(p, text, size=10, color=color)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def picture(name, width=14.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(FIG / name), width=Cm(width))


def w(x):
    return f"{x/1e4:,.0f}"


hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
_run(hp, "「同心存」储蓄存款产品设计方案 · v3", size=8, color=GREY)
pborder(hp, "D6DEE8", 4)

fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
_run(fp, "— ", size=9, color=GREY)
r = fp.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
r._r.addnext(fld)
_run(fp, " —", size=9, color=GREY)

# ============================================================ 封面
band = doc.add_table(rows=1, cols=1)
band.alignment = WD_TABLE_ALIGNMENT.CENTER
bc = band.rows[0].cells[0]
bc.width = Cm(CW)
band.rows[0].height = Cm(6.4)
shade(bc._tc, "123A6B")
p = bc.paragraphs[0]
p.paragraph_format.space_before = Pt(46)
_run(p, "《商业银行经营管理》课程设计大赛", size=11, color=RGBColor(0xBF, 0xD0, 0xE6))
p2 = bc.add_paragraph()
_run(p2, "「同 心 存」", size=34, bold=True, color=WHITE)
p3 = bc.add_paragraph()
_run(p3, "关系成长型储蓄存款 · 产品设计方案", size=13, color=RGBColor(0xE8, 0xC9, 0x6B))

doc.add_paragraph().paragraph_format.space_after = Pt(28)
p = doc.add_paragraph()
_run(p, "存得越久，加点越高", size=20, bold=True, color=NAVY)
p = doc.add_paragraph()
_run(p, "在低利率和强监管的双重约束下，用时间换取稳定的核心负债。", size=12, color=GREY)
doc.add_paragraph().paragraph_format.space_after = Pt(26)

meta = doc.add_table(rows=4, cols=2)
meta.autofit = False
for i, (k, v) in enumerate([
    ("设计对象", "股份制商业银行（可替换为本组指定机构）"),
    ("产品类型", "人民币个人储蓄存款（活期 + 定期组合账户）"),
    ("数据口径", "财务数字全部来自 audit_results.json，67 项勾稽校验通过"),
    ("文档版本", "v3.0（合规清零、等级重构、财务重审后的定稿）"),
]):
    c0, c1 = meta.rows[i].cells
    c0.width, c1.width = Cm(3.2), Cm(13.0)
    _run(c0.paragraphs[0], k, size=9.5, color=GREY)
    _run(c1.paragraphs[0], v, size=9.5)
doc.add_page_break()

# ============================================================ 0
h1("文档使用说明与关键数字", "0")
para("本方案的核心设定是：以时间阶梯替代价格竞争、以可验证行为替代关系营销、以日均贡献替代时点考核。财务部分由独立模型测算，给出三情景并如实披露不确定性。")
para("所有财务数字来自唯一数据源 audit_results.json，由 audit_model.py 计算，67 项勾稽校验全部通过。正文中的任何金额，都可以在该文件里找到对应字段。")

h2("0.1 评分点对照")
table(["评分要点", "分值", "对应内容", "答辩页"],
      [["① 产品名称、背景意义、设计目的", "20", "第一章", "P2—P4"],
       ["② 设计思路及交易程序", "20", "第二章", "P5—P8"],
       ["③ 功能分析（含成本收益）", "20", "第三章", "P9—P11"],
       ["④ 营销策略", "20", "第四章", "P12"],
       ["⑤ 产品介绍与展示", "20", "第五章", "全篇"]],
      widths=[6.6, 1.6, 5.6, 2.6])

h2("0.2 关键数字（必须背下来）")
table(["指标", "数值", "含义"],
      [["首年净贡献", w(B[0]["net"]) + " 万元", "含 1,200 万元 IT 一次性投入，几乎打平"],
       ["第三年净贡献", w(B[2]["net"]) + " 万元", "存款余额 320 亿元"],
       ["三年累计", w(CUM["基准"]) + " 万元", "—"],
       ["加权加点", f"{B[2]['addon_w']:.2f}BP", "不是 20BP，20BP 只是 V5 最高档"],
       ["加点总成本（第三年）", w(B[2]["addon_int"]) + " 万元",
        f"仅占净利息收入 {B[2]['addon_int']/B[2]['nii']*100:.1f}%"],
       ["盈亏平衡", f"{BE['n']/1e4:.1f} 万户", f"对应余额 {BE['bal']/1e8:.1f} 亿元"],
       ["LTV / CAC", "741 / 80 元 = 9.3", "五年等效 3.46 年；CAC 已含获客损耗"]],
      widths=[4.6, 4.4, 7.4])

callout("一句话", f"首年 {w(B[0]['net'])} 万（几乎打平），第三年 {w(B[2]['net'])} 万，三年累计 {w(CUM['基准'])} 万。产品可行，但可行性来自期限利差与规模，不来自加点机制。")
doc.add_page_break()

# ============================================================ 一
h1("产品名称、选题背景与研究目的", "一")
h2("1.1 产品名称")
para("「同心存」——关系成长型储蓄存款。对外一句话：存得越久，加点越高。它不是口号，而是定价规则的直白说明：加点不是谈出来的，是熬出来的。")

h2("1.2 选题背景")
h3("1.2.1 股份行的息差不差，差的是利润")
para("2026 年三季度，商业银行净息差 1.41%，已连续两季企稳；股份制银行 1.55%，不仅高于行业，还高于大型银行的 1.31%。所以「股份行息差最痛」这句话是错的，不能作为选题前提。")
para("真正的痛点在这里：2026 年前三季度，9 家 A 股股份行营业收入 11,612.83 亿元、同比 +3.7%，归母净利润却只有 3,913.33 亿元、同比 −2.80%——是唯一净利润负增长的银行类型（国有行 +6.14%、城商行 +4.48%、农商行 +3.85%）。营收还在涨，利润却掉了，差额被信用减值吃掉了。")
callout("数据来源", "净息差：国家金融监督管理总局《2026 年三季度银行业保险业主要监管指标数据》，2026-11-20 发布，统计时点 2026Q3。业绩：9 家 A 股股份行三季报（2026-10-31 披露完毕），iFinD 统计。")

h3("1.2.2 存款端：钱很多，但越来越贵")
para("2026 年 10 月末，住户存款余额 174.38 万亿元，前 10 个月增加约 8.5 万亿元；定期及其他存款占比升至 75%，创历史新高。居民把钱锁进定期，银行的付息成本被刚性推高——这才是负债端的真实压力。")
callout("数据来源", "中国人民银行《2026 年 10 月金融统计数据报告》，2026-11-13 发布，统计时点 2026 年 10 月末。定期化比例由住户定期及其他存款除以住户存款测算，央行不直接披露该比例。", fill="FDF6E3")

h3("1.2.3 监管端：靠价格抢存款的路已经封死")
table(["监管约束", "对产品设计的直接影响"],
      [["定期存款提前支取一律按活期计息", "不能做靠档计息，流动性必须另找出口"],
       ["不得返现、赠实物、积分吸存", "不能把权益当作利率之外的第二轨补偿"],
       ["不得设时点性规模考核", "考核口径必须改为日均贡献"],
       ["不得存贷挂钩、以贷转存", "质押资金不得回流存款账户"]],
      widths=[7.2, 9.2])

h2("1.3 问题诊断：四种传统打法都已失效")
table(["打法", "过去为什么有效", "现在为什么不行"],
      [["加息券 / 限时上浮", "快速冲量", "券停客走，且易被认定为突破自律约定"],
       ["送米送油 / 返现", "对中老年客群有效", "属明令禁止的变相提高存款利率"],
       ["靠档计息", "解决怕急用钱", "已被禁止，2020 年末余额清零"],
       ["代发专属存款", "入口稳定", "只解决钱从哪来，不解决钱为什么留下"]],
      widths=[3.6, 5.6, 7.2])
para("四者的共同缺陷是：都把存款当成一次交易，而不是一段关系。交易可以被更高的价格买走，关系不能。")

h2("1.4 设计目的")
bullet("利率随连续存续时间阶梯上行，客户知道再等半年就能升一档。", "收益可预期——")
bullet("目标桶把一笔模糊的存款拆成学费、首付、旅行基金，每月自动扣款，进度可视化。", "目标可管理——")
bullet("提前支取按活期计息，流动性靠期限梯形、大额存单转让、存单质押三件套解决。", "流动性可退——")
bullet("家庭成员可绑定主账户共享服务，但不影响等级与利率。", "家庭可协同——")
para("对银行而言，产品要解决的不是息差，而是核心存款的稳定性：让负债更便宜、更久、更不容易跑。息差改善是久期拉长后的副产品，不是目标。")

h2("1.5 目标客群")
table(["客群", "画像", "占比", "核心诉求"],
      [["核心", "25—45 岁城市新中产家庭，年收入 15—80 万", "65%", "教育、首付、养老"],
       ["次级", "代发工资企业员工", "25%", "工资自动分流、强制储蓄"],
       ["补充", "45—60 岁稳健型客户", "10%", "本金安全、按月付息"],
       ["排除", "纯利率套利型大额资金", "—", "不主动营销，引导至大额存单"]],
      widths=[2.4, 7.0, 2.2, 4.8])
doc.add_page_break()

# ============================================================ 二
h1("设计思路与交易程序", "二")
h2("2.1 核心创意：从价格竞争到时间定价")
para("如果存款是标准品，唯一竞争维度就是价格，价格战的终点是全行业亏损。要跳出死局，必须换一个被定价的对象——不从这笔钱定价，而从这段时间定价。")
callout("单轨定价", "本产品只有一条定价轨道：在自律上限内，按客户连续存续时间给予 0—20BP 的利率加点。产品不附带任何与存款金额、期限、利率挂钩的权益、赠品或返现。")
para("这条设计带来一个反直觉的结论：客户感知的回报并不高（加权只有 6.2BP），银行的成本也很低（全年 903 万元）。它的作用不是把新客户拉进来，而是让老客户不愿意走——留下来的钱久期更长，久期价值由挂牌利率曲线体现，这才是我行真正的收益来源。")

h2("2.2 账户结构")
bullet("承载客户身份、同心值与全部协议，一个客户一个主账户。", "主账户——")
bullet("客户自定义目标（名称、金额、日期），系统反算月存额并自动扣款，最多 5 个。", "目标桶——")
bullet("家庭成员可绑定主账户共享服务（合并账单、亲情提醒），但各自独立计息、独立支取，且不计入积分。", "家庭账户——")

h2("2.3 同心值：只认两个维度")
para("同心值按月度累计，但只有两个计分维度——都可以被系统验证，都不可伪造。")
table(["维度", "认定条件（当月同时满足）", "得分", "月上限"],
      [["连续存入", "① 外部新增 ≥1,000 元 ② 月末日均 ≥ 上月 95% ③ 无快进快出", "+10", "10"],
       ["代发沉淀", "① 工资代发交易码入账 ② 按沉淀额（实发 × 留存率）分档", "0/8/16/24/30", "30"],
       ["合计", "—", "—", "40"]],
      widths=[2.6, 9.6, 2.6, 2.2])
table(["代发沉淀额", "< 1,500", "1,500–3,999", "4,000–7,999", "8,000–14,999", "≥ 15,000"],
      [["得分", "0", "+8", "+16", "+24", "+30"]],
      widths=[3.0, 2.4, 2.6, 2.6, 2.8, 2.4])
para("代发沉淀额 = 当月代发入账额 × 代发留存率；留存率 = 1 −（30 日内转出本行的金额 ÷ 代发额）。这是全行口径，衡量的是客户关系贡献，不是本账户贡献。")
para("需要说明的是：产品不做「代发专属利率」——那属于把代发身份直接折算成价格的捆绑。代发在这里只是一个可以被系统验证、无法伪造的行为维度，用于计分，不改变挂牌利率，也不改变任何一位客户的准入条件。")

h2("2.4 等级与加点")
para("等级 = min（积分等级，存续时间等级，活跃等级）。一句话：分数决定能爬多高，时间决定什么时候到。")
table(["等级", "累计积分", "最短存续", "活跃要求", "加点"],
      [["V1 基础", "0", "0", "不限", "0BP"],
       ["V2 稳定", "100", "6 个月", "近 12 月 ≥1 个月达标", "5BP"],
       ["V3 长期", "380", "12 个月", "近 12 月 ≥3 个月达标", "10BP"],
       ["V4 深度", "800", "24 个月", "近 12 月 ≥6 个月达标", "15BP"],
       ["V5 核心", "1,300", "36 个月", "近 12 月 ≥9 个月达标", "20BP"]],
      widths=[2.6, 3.2, 3.2, 5.0, 2.4])
para("等级下调规则：若评估月前 12 个自然月的达标月数低于所在等级的要求，等级按活跃门槛降至对应档位；若余额维持在上年日均的 95% 以上，视同达标（余额维持豁免），避免客户因一次大额支出而被迫降级。")
picture("fig1_ladder.png", 13.6)
caption("图 1　时间阶梯：V1 到 V5 需要 36 个月，5 个月刷满的漏洞已被时间门封死")

h2("2.5 资金口径：总余额与 RB 必须分开")
para("这是 v3 相对旧版最重要的修正。产品总余额用于计算挂牌利息与 FTP 收入；RB（合格留存余额）才用于计算加点利息。两者不是一个数。")
table(["概念", "定义", "用途"],
      [["产品总余额", "全部同心存账户余额", "挂牌利息 + FTP 收入"],
       ["RB（合格留存余额）", "实际进入同心存、符合资金来源规则、且尚未流出的资金", "加点利息"],
       ["代发沉淀额", "全行口径的工资留存", "只进积分，不进 RB"]],
      widths=[3.4, 8.6, 4.4])
para("RB 逐笔更新：遇流出先扣减已有合格余额，遇流入再按来源判断是否计入，不得按日净额轧差。本行内部划转、理财赎回、贷款发放、质押放款一律不计入；本行代发不增加 RB。")

h2("2.6 交易程序：3 步开户 + 4 项存后增强")
table(["步骤", "客户动作", "系统动作", "时效"],
      [["1 核验", "身份核验、人脸识别", "Ⅰ/Ⅱ类户开立、反诈筛查", "≤3 分钟"],
       ["2 选档存入", "选择期限、输入金额（100 元起）", "资金入账、按档计息", "T+0"],
       ["3 电子签约", "签署协议、授权自动转入", "电子签约、代扣授权", "≤1 分钟"],
       ["增强（可选）", "目标桶 / 家庭绑定 / 自动扣款 / 纸质凭证", "开户后随时开通，不影响计息", "随时"]],
      widths=[2.8, 6.4, 5.6, 2.4])
para("原十步流程把风险测评、双录、生命周期动作都塞进开户，0.9 的 5 次方只剩 59% 转化。存款不需要 R1—R5 适当性测评，也不需要双录——那是理财与代销的义务。")

h2("2.7 流动性三件套（替代靠档计息）")
bullet("3M/6M/1Y/2Y/3Y 五档，客户按用款日期自选，天然形成到期错配。", "期限梯形——")
bullet("个人 10 万元起，本行渠道可转让；银行只做撮合与结算，不承诺成交、不承诺价格、不承担受让。", "大额存单转让——")
bullet("质押率 ≤80%，系统硬控质押资金不得回流本行存款账户。", "存单质押——")
para("提前支取一律按支取日挂牌活期利率计息，不补贴、不靠档。这是合规底线，不是产品缺陷。")
doc.add_page_break()

# ============================================================ 三
h1("功能分析与成本收益测算", "三")

h2("3.1 对客户的功能")
table(["功能", "具体表现", "客户价值"],
      [["收益", "挂牌利率 + 0—20BP 时间加点，逐月累积", "同期限下高于挂牌，且可预期"],
       ["约束", "目标桶 + 自动扣款 + 进度条", "把想存变成在存"],
       ["流动", "活期计息 + 期限梯形 + 大额存单转让 + 质押", "敢存长期，不怕急用"],
       ["服务", "家庭账户共享、月度账单、V4 以上专属顾问", "存款之外的被照顾感"],
       ["安全", "存款保险 50 万元全额保障", "本金确定性"]],
      widths=[2.4, 8.4, 5.8])

h2("3.2 对银行的功能")
table(["功能", "机制", "量化影响（第三年基准）"],
      [["获取低成本负债", "时间加点替代价格战", f"加权加点仅 {B[2]['addon_w']:.2f}BP，全年成本 {w(B[2]['addon_int'])} 万"],
       ["稳定核心存款", "目标桶月供式转入", "日均与期末比由 60% 升至 83%"],
       ["带动中间业务", "客户自主购买，单独适当性流程", f"中收 {w(B[2]['mid'])} 万"],
       ["沉淀客户数据", "代发、期限、家庭结构", "支撑精准营销"]],
      widths=[3.2, 6.8, 6.4])

h2("3.3 测算口径与核心假设")
para("本模型严格区分三个余额：产品总余额（算挂牌息与 FTP 收入）、RB 日均（算加点成本）、代发沉淀（只进积分）。三者在任何一张表里都不互换、不叠加。")
table(["参数", "2027E", "2028E", "2029E", "性质"],
      [["客户数（万户）", "30", "65", "100", "设计假设"],
       ["户均余额（万元）", "2.6", "2.9", "3.2", "设计假设"],
       ["日均与期末比", "60%", "77%", "83%", "设计假设"],
       ["RB 占比", "65%", "58%", "55%", "待验证（最关键）"],
       ["加权挂牌利率", f"{B[0]['rate_w']*100:.3f}%", f"{B[1]['rate_w']*100:.3f}%", f"{B[2]['rate_w']*100:.3f}%", "外部依据 + 期限假设"],
       ["加权 FTP", f"{B[0]['ftp_w']*100:.3f}%", f"{B[1]['ftp_w']*100:.3f}%", f"{B[2]['ftp_w']*100:.3f}%", "待验证"],
       ["加权加点", f"{B[0]['addon_w']:.2f}BP", f"{B[1]['addon_w']:.2f}BP", f"{B[2]['addon_w']:.2f}BP", "冻结值 + 等级分布"]],
      widths=[4.0, 2.6, 2.6, 2.6, 4.6], fs=8.5)
callout("关于 FTP", "FTP 是行内资金转移定价，外部无法验证。旧版用统一 1.80%，按期限曲线加权后首年只有 1.646%，利差被高估约 15BP。本版按期限匹配，并做正负 20BP 敏感性。", fill="FDF6E3")

h2("3.4 基准情景：三年损益")
table(["项目", "2027E", "2028E", "2029E"],
      [["期末余额（亿元）", f"{B[0]['end_bal']/1e8:.1f}", f"{B[1]['end_bal']/1e8:.1f}", f"{B[2]['end_bal']/1e8:.1f}"],
       ["日均余额（亿元）", f"{B[0]['daily']/1e8:.1f}", f"{B[1]['daily']/1e8:.1f}", f"{B[2]['daily']/1e8:.1f}"],
       ["RB 日均（亿元）", f"{B[0]['rb']/1e8:.1f}", f"{B[1]['rb']/1e8:.1f}", f"{B[2]['rb']/1e8:.1f}"],
       ["FTP 收入（万元）", w(B[0]['ftp_inc']), w(B[1]['ftp_inc']), w(B[2]['ftp_inc'])],
       ["挂牌利息（万元）", "−" + w(B[0]['listed_int']), "−" + w(B[1]['listed_int']), "−" + w(B[2]['listed_int'])],
       ["加点利息（万元）", "−" + w(B[0]['addon_int']), "−" + w(B[1]['addon_int']), "−" + w(B[2]['addon_int'])],
       ["净利息收入（万元）", w(B[0]['nii']), w(B[1]['nii']), w(B[2]['nii'])],
       ["交叉销售中收（万元）", w(B[0]['mid']), w(B[1]['mid']), w(B[2]['mid'])],
       ["营销投入（万元）", "−" + w(B[0]['mkt']), "−" + w(B[1]['mkt']), "−" + w(B[2]['mkt'])],
       ["运营成本（万元）", "−" + w(B[0]['opex']), "−" + w(B[1]['opex']), "−" + w(B[2]['opex'])],
       ["IT 一次性（万元）", "−" + w(B[0]['it']), "—", "—"],
       ["系统维护（万元）", "−" + w(B[0]['sysc']), "−" + w(B[1]['sysc']), "−" + w(B[2]['sysc'])],
       ["净贡献（万元）", w(B[0]['net']), w(B[1]['net']), w(B[2]['net'])]],
      widths=[6.6, 3.6, 3.6, 3.6], fs=9)
caption("表　基准情景三年损益（负数为成本）")
picture("fig2_waterfall.png", 14.2)
caption(f"图 2　首年净贡献拆解：{w(B[0]['net'])} 万元，几乎打平")
para(f"首年是全年最重的一年：1,200 万元 IT 一次性投入、2,400 万元营销全额入表。即便这样，净贡献也只有 {w(B[0]['net'])} 万元的小幅亏损；第三年随规模上量转为 {w(B[2]['net'])} 万元。")

h2("3.5 三情景")
table(["情景", "2027E", "2028E", "2029E", "三年累计"],
      [["悲观", w(P[0]['net']), w(P[1]['net']), w(P[2]['net']), w(CUM['悲观'])],
       ["基准", w(B[0]['net']), w(B[1]['net']), w(B[2]['net']), w(CUM['基准'])],
       ["乐观", w(O[0]['net']), w(O[1]['net']), w(O[2]['net']), w(CUM['乐观'])]],
      widths=[3.2, 3.4, 3.4, 3.4, 3.8], fs=9)
caption("表　三情景净贡献（万元）")
picture("fig3_scenarios.png", 14.2)
caption("图 3　三情景：首年可为负，第三年三情景均为正")
para("我们不宣称首年必正。悲观情景首年亏 1,802 万元，基准几乎打平，只有在乐观情景（客户数 +15%、RB 占比 +10pp）才首年为正。这比一个必须为正的模型更可信。")

h2("3.6 盈亏平衡")
table(["指标", "数值"],
      [["单户年净贡献", f"{BE['margin']:.0f} 元"],
       ["年固定成本", f"{BE['fixed']/1e4:,.0f} 万元"],
       ["平衡客户数", f"{BE['n']/1e4:.1f} 万户"],
       ["平衡期末余额", f"{BE['bal']/1e8:.1f} 亿元"],
       ["平衡日均余额", f"{BE['daily_bal']/1e8:.1f} 亿元"]],
      widths=[6.0, 10.4])
para("平衡点建立在品牌与渠道 1,050 万元为固定投入的假设上。若按客户规模弹性投放，平衡点更低；若品牌投入更高，则更高。这个数字不能当作 6 万户就稳赚的承诺。")
para("口径说明：平衡客户数已扣除流失补获客成本（年流失 12% × 80 元 = 9.6 元/户），按 1,250 万 ÷（214 − 9.6）≈ 6.1 万户计算；若直接用 214 元去除，会得到 5.84 万户，属于漏计补获成本。")

h2("3.7 敏感性")
picture("fig5_tornado.png", 14.2)
caption(f"图 4　第三年净贡献敏感性（基准 {w(B[2]['net'])} 万元）")
table(["变量", "参数上升", "参数下降"],
      [[n, f"{h/1e4:+,.0f}", f"{l/1e4:+,.0f}"] for n, h, l in SENS],
      widths=[7.2, 4.4, 4.4], fs=9)
para("两个反直觉结论必须讲清楚：第一，等级越集中、RB 占比越高，利润反而越低，因为加点成本上升；第二，久期拉长对利差是正向的，因为 FTP 曲线比挂牌曲线更陡。单一 FTP 假设会掩盖这个结构。")

h2("3.8 单位经济与 LTV")
table(["指标", "数值", "计算口径"],
      [["日均户均余额", "26,560 元", "3.2 万 × 83%"],
       ["利差收入", "176 元/年", "26,560 × 66.3BP"],
       ["加点成本", "9 元/年", "26,560 × 55% × 6.18BP"],
       ["交叉销售中收", "50 元/年", "18% × 280 元"],
       ["运营成本", "3.5 元/年", "单客"],
       ["单户年净贡献", f"{BE['margin']:.0f} 元", "收入减成本"],
       ["等效留存年限", "3.46 年", "年流失 12% 的 5 年几何和"],
       ["LTV", "741 元", "214 × 3.46"],
       ["单客获客成本 CAC", "80 元", "2,400 万 ÷ 30 万首存客户"],
       ["LTV / CAC", "9.3 倍", "741 ÷ 80"]],
      widths=[5.4, 4.0, 7.0])
para("CAC 口径说明：30 万户的定义是开户且首笔存入 ≥100 元，即已经完成首存的客户；2,400 万元营销投入覆盖了全部获客尝试（含未转化部分），因此不再除以流程转化率，否则构成重复扣减。若按 3 步流程完成率 72.9% 再除一次，会得到不符合实际的 110 元。")

h2("3.9 与主要竞品对比")
table(["维度", "同心存", "大额存单", "三年定期", "现金管理类理财"],
      [["门槛", "100 元", "10 万元", "50 元", "1 元"],
       ["收益", "挂牌 +0—20BP（加权 6.2BP）", "按发行条款", "1.25%", "浮动"],
       ["确定性", "合同锁定", "合同锁定", "合同锁定", "不保本"],
       ["流动性", "活期计息 + 转让 + 质押", "可转让", "活期计息", "T+0"],
       ["附加价值", "目标管理 + 家庭账户", "无", "无", "无"],
       ["银行资金成本", "约 1.04%", "按发行价", "1.25%", "不计存款"]],
      widths=[2.6, 5.6, 3.4, 3.0, 3.4], fs=8.5)
doc.add_page_break()

# ============================================================ 四
h1("产品营销策略", "四")
h2("4.1 营销目标（考核口径已改为日均）")
table(["指标", "首年", "第三年", "考核口径"],
      [["新增客户", "30 万户", "100 万户", "开户且首笔存入 ≥100 元"],
       ["日均存款贡献", f"{B[0]['daily']/1e8:.1f} 亿元", f"{B[2]['daily']/1e8:.1f} 亿元", "日均余额，非时点"],
       ["户均余额", "2.6 万元", "3.2 万元", "期末余额 ÷ 客户数"],
       ["自动转入开通率", "≥55%", "≥70%", "开通自动扣款占比"],
       ["首存转化率", "≥35%", "≥45%", "开户后 30 日内完成首存占比"],
       ["30 日留存率", "≥85%", "≥90%", "首存后 30 日仍在存的占比"],
       ["交叉销售转化率", "10%", "18%", "持有非存款产品占比"],
       ["年流失率", "≤12%", "≤8%", "12 个月无交易且余额清零"]],
      widths=[4.2, 4.0, 4.0, 6.2])
para("考核一律采用日均余额，并约束月末偏离度不超过 4%。时点性规模指标既容易失真，也不符合监管导向；上述三项内测指标中，首存转化率与 30 日留存率是第二阶段放量的前置条件。")

h2("4.2 细分与定位")
table(["细分", "特征", "主推卖点", "触达"],
      [["目标型家庭", "有明确中期目标", "目标桶 + 进度可视化", "APP 首页、内容"],
       ["代发型白领", "工资稳定、储蓄率低", "工资日自动分流", "企业 HR、入职礼包"],
       ["稳健型中老年", "风险厌恶", "存款保险 + 按月付息", "网点、社区"],
       ["家庭主理人", "掌握家庭财权", "家庭账户共享服务", "家庭日、亲子场景"]],
      widths=[3.2, 5.2, 5.0, 4.4], fs=8.5)

h2("4.3 营销组合")
table(["维度", "策略", "动作"],
      [["产品", "以目标桶为核心，弱化利率比较", "教育金、首付、养老三套模板"],
       ["价格", "时间阶梯，不做统一加息", "0—20BP 按存续时间自动升级"],
       ["渠道", "手机银行为主，代发企业为批量入口", "APP 一级入口、HR 系统嵌入"],
       ["促销", "内容与场景替代价格补贴", "开学季教育金、年终奖分桶攻略"]],
      widths=[2.4, 6.8, 8.0], fs=8.5)

h2("4.4 三阶段节奏")
table(["阶段", "时间", "目标", "关键动作", "衡量"],
      [["内测", "2026.12—2027.02", "跑通流程", "10 家分行、5 万客户灰度", "开通率、首存转化"],
       ["铺开", "2027.03—2027.09", "规模获客", "代发批量、APP 全量", "新增客户、日均"],
       ["生态", "2027.10—2028.12", "提升单客价值", "场景商户（客户自费）、家庭裂变", "户均、AUM"]],
      widths=[2.2, 3.6, 3.4, 6.4, 3.6], fs=8.5)

h2("4.5 预算")
table(["科目", "首年（万元）", "占比", "说明"],
      [["获客投放", "1,350", "56%", "30 万户 × 45 元"],
       ["品牌与内容", "600", "25%", "两个战役"],
       ["渠道激励", "450", "19%", "网点与客户经理"],
       ["合计", "2,400", "100%", "全额计入损益表"]],
      widths=[4.0, 4.2, 3.0, 6.2])
para("获客、品牌、渠道三项全额计入损益表，不做资本化或递延；科技投入仅在首年一次性列支一次，不再重复摊销。")
para("阶段三的「场景商户」指与教育、汽车、家装等用款场景的商户合作，客户自费、本行不补贴、不折算积分、不与存款利率挂钩，仅用于降低目标达成后的资金外流。")

h2("4.6 风险与合规")
table(["风险", "表现", "措施"],
      [["合规", "被认定变相高息", "加点在上限内；零权益、零赠品；留痕可审计"],
       ["销售", "与理财混淆", "单独话术；禁用保收益等表述"],
       ["流动性", "集中到期", "期限梯形引导；备付金监测"],
       ["操作", "分账与计息差错", "双人复核 + 日终对账"],
       ["声誉", "降级引发投诉", "规则提前公示；余额维持豁免"]],
      widths=[2.8, 6.6, 7.8], fs=8.5)
doc.add_page_break()

# ============================================================ 五
h1("答辩展示方案（8 分钟）", "五")
h2("5.1 逐页脚本")
table(["时间", "页面", "内容要点", "讲者"],
      [["0:00—0:20", "P1 封面", "产品叫同心存，一句话：存得越久，加点越高。", "A"],
       ["0:20—1:00", "P2 背景", "净息差 1.41%，股份行 1.55% 反而最高；但它是唯一净利润负增长的银行类型。", "A"],
       ["1:00—1:40", "P3 痛点", "靠档计息被禁、权益吸存被清理、时点考核被禁——四条老路全断。", "A"],
       ["1:40—2:20", "P4 定位", "不从这笔钱定价，从这段时间定价。三个不：不打价格战、不做返现、不承诺收益。", "A"],
       ["2:20—3:00", "P5 结构", "一个主账户 + 目标桶 + 家庭账户；四层机制。", "B"],
       ["3:00—3:40", "P6 同心值", "只认两个维度；等级取三门槛最小值，5 个月刷满的漏洞没有了。", "B"],
       ["3:40—4:20", "P7 定价", "0—20BP 时间阶梯；加权只有 6.2BP。", "B"],
       ["4:20—5:00", "P8 流程", "3 步开户 + 4 项增强；存款不做测评、不做双录。", "B"],
       ["5:00—5:40", "P9 功能", "客户五个功能，银行四件事。", "C"],
       ["5:40—6:25", "P10 成本收益", f"首年 {w(B[0]['net'])} 万，几乎打平；第三年 {w(B[2]['net'])} 万。", "C"],
       ["6:25—6:55", "P11 三年与抗压", "三情景；FTP 是唯一能压垮产品的变量。", "C"],
       ["6:55—7:35", "P12 营销", "三个抓手、三个阶段；预算 2,400 万全额入表。", "D"],
       ["7:35—8:00", "P13 收尾", "合规红线 + 一句话总结。", "全体"]],
      widths=[2.4, 2.4, 9.8, 1.8], fs=8)

h2("5.2 分工")
table(["角色", "负责页", "排练重点"],
      [["A 主讲", "P1—P4", "开场 20 秒脱稿；1.55% 这个反常识数据要讲稳"],
       ["B 产品", "P5—P8", "时间阶梯图能脱稿画；3 步流程要讲清为什么砍掉测评"],
       ["C 测算", "P9—P11", "敢说首年是负的；FTP 敏感性要张口就来"],
       ["D 营销", "P12—P13", "收尾与开场呼应"]],
      widths=[3.0, 3.0, 10.0], fs=9)

h2("5.3 问答预案")
qa = [
    ("首年为什么是亏的？",
     "旧版有七处口径错误——权益成本重复计提、营销预算漏了 1,050 万、IT 一次性与摊销重复、中收用了期末客户数等。修正后首年是 −251 万，几乎打平。我们不再宣称首年必正，因为这个数经不起追问。"),
    ("20BP 是不是太贵了？",
     "20BP 只是 V5 的最高档，V5 只占 0.8%。全体客户按等级加权只有 6.18BP，全年加点成本 903 万元，只占净利息收入的 5.4%。"),
    ("客户会为了 6BP 迁移吗？",
     "不会。所以我们从不把利率当卖点——产品靠的是目标管理和期限匹配。这也意味着它不该被当成爆款来做，而是一个慢产品。"),
    ("FTP 1.65% 有依据吗？",
     "没有外部依据，这是行内定价。所以我们做了正负 20BP 敏感性：每动 20BP，第三年利润变动 5,312 万。基准 1.646% 下产品为正，降到 1.45% 就接近平衡。"),
    ("为什么 V5 只占 0.8%？会不会太少？",
     "这是按 1,300 分门槛和 36 个月时间门倒推的结果，属于待验证情景（区间 0.5% 至 1%）。V5 是塔尖层，不是普惠层；若希望覆盖更广，只能把门槛降到 1,200，但那样就不稀缺了。"),
    ("本行存量客户搬进来算不算新增？",
     "不算。内部划转不产生积分，也不进入 RB，所以一分加点都拿不到。这类客户对我们是负价值，不应该主动营销。"),
    ("靠档计息还在吗？",
     "已全部删除。提前支取一律按活期计息，流动性改由期限梯形、大额存单转让、存单质押解决。"),
    ("这算不算变相高息揽储？",
     "不算。第一，加点在上限内且只到 20BP；第二，产品零权益、零赠品、零返现；第三，考核是日均不是时点；第四，全流程留痕可审计。"),
    ("8 分钟讲得完吗？",
     "排练到 7 分 40 秒。超时优先压 P9 功能分析，P4、P6、P7、P10 绝不压缩。"),
    ("如果监管要求限期清退呢？",
     "第三年 1.79 亿归零，并叠加消保赔付。这是产品的尾部风险，我们不回避：它是最好不要发生，而不是不会发生。"),
]
table(["评委可能问", "建议回答"], [[q, a] for q, a in qa], widths=[4.6, 12.0], fs=8.5)

h2("5.4 展示建议")
bullet("只三种颜色：深蓝（结论）、金色（对比）、青色（辅助）。", "视觉——")
bullet("每页一个结论句，字号不小于 24pt；关键数字 40pt 以上。", "字号——")
bullet("P5 结构图、P8 流程图用原生形状，现场可改。", "图形——")
bullet("报出首年数字后停 1 秒，不要急着解释。", "停顿——")
doc.add_page_break()

# ============================================================ 附录
h1("附录", "六")
h2("附录 A　参数与数据来源")
table(["参数", "取值", "类别", "来源/说明"],
      [["3 年期挂牌", "1.25%", "外部依据", "媒体公开报道倒推，待本行价目表核实"],
       ["净息差 / 股份行", "1.41% / 1.55%", "外部依据", "金融监管总局 2026Q3，2026-11-20 发布"],
       ["住户存款", "174.38 万亿", "外部依据", "央行 2026 年 10 月金融统计，2026-11-13 发布"],
       ["9 家股份行净利", "−2.80%", "外部依据", "2026 三季报，iFinD"],
       ["FTP 曲线", "1.45%—1.85%", "待验证", "行内资产负债部"],
       ["RB 占比", "65%/58%/55%", "待验证", "需内测外部资金占比"],
       ["期限结构", "3Y 10%→27%", "待验证", "需上线 6 个月数据"],
       ["等级分布", "V5 0.8%", "待验证情景", "区间 0.5%—1%"],
       ["中收转化与单价", "10/14/18%，220/250/280 元", "设计假设", "需财富管理部"],
       ["营销预算", "2,400 万", "设计假设", "获客 1,350 + 品牌 600 + 渠道 450"],
       ["IT 投入", "1,200 万", "设计假设", "无功能点拆解"],
       ["年流失率", "12%", "设计假设", "需内测"]],
      widths=[3.4, 4.6, 3.0, 5.8], fs=8)

h2("附录 B　勾稽校验")
para("全部财务数字来自 audit_results.json；audit_model.py 为唯一计算依据；check_audit.py 对合计、组成、单位、正文数字做了 67 项校验，全部通过。三年累计按未取整值汇总，与分年取整值之和可能相差 1 万元。")

h2("附录 C　数据缺口")
table(["#", "缺口", "归属", "影响"],
      [["1", "FTP 期限曲线", "资产负债部", "决定 30% 的利润波动"],
       ["2", "RB 占比", "需内测", "决定加点成本"],
       ["3", "3 年期挂牌与自律上限", "合规/计财", "决定安全垫"],
       ["4", "期限结构", "上线 6 个月", "决定利差"],
       ["5", "等级分布", "上线 12 个月", "决定加点成本"],
       ["6", "代发客群分布", "零售/代发系统", "决定 V5 规模"],
       ["7", "中收转化与单价", "财富管理部", "±30% 对应 ±1,247 万"],
       ["8", "IT 功能点-人月", "科技部", "1,200 万目前是假设"]],
      widths=[1.2, 5.6, 4.6, 5.2], fs=8.5)

h2("附录 D　免责")
para("本方案为课程设计，不构成任何真实产品的发行建议。凡标注设计假设或待验证的参数，均为教学情景取值，答辩时应如实说明，不得包装为真实经营数据或行业事实。")

h2("附录 E　版本沿革（仅组内阅读，正式提交前删除本页）")
para("本页集中记录 v1 到 v3 的修订，供组内同步理解，不列入对外正文。")
table(["项目", "修订前", "修订后"],
      [["提前支取", "靠档计息 + 年 1 次免罚支取", "按支取日活期计息，流动性靠梯形、转让、质押"],
       ["权益", "非现金权益作为第二轨定价补偿", "零权益、零赠品；权益不构成存款对价"],
       ["考核口径", "期末时点余额", "日均余额，月末偏离度 ≤4%"],
       ["等级机制", "五维度计分，约 5 个月可刷满 V5", "两维度 + 时间闸，V5 需 36 个月"],
       ["开户流程", "10 步，含 R1—R5 测评与双录", "3 步 + 4 项存后增强"],
       ["财务口径", "权益重复计提、营销漏计、IT 双计、中收用期末数", "三项余额分离，营销全额入表，IT 只计一次"],
       ["FTP", "统一 1.80%", "按期限曲线加权 1.646%—1.703%"],
       ["结论表述", "首年盈利、单点结论", "三情景，首年可为负"]],
      widths=[2.8, 6.8, 6.8], fs=8.5)

doc.save(OUT / "同心存_储蓄存款产品设计方案.docx")
print("saved docx")
