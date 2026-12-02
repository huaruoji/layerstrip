"""Build the 8-slide deck (pptx) and an HTML preview from one spec."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

INK = "16181D"; PAPER = "FBFAF7"; ACCENT = "A03A2A"; MUTED = "6B6B6B"; RULE = "D9D5CC"
LATIN = "Arial"; EA = "Microsoft YaHei"
W, H = 13.333, 7.5

SLIDES = [
    {"kind": "cover",
     "title": "谁在换气？",
     "sub": "《发如雪》里的源唱、音色与听者判断",
     "foot": "UCUG2603 东亚流行音乐 · 期末项目 · 2026 年 12 月 3 日 · Yunuo Wang",
     "notes": "0:00-0:10 开场，不念标题。"},
    {"kind": "statement",
     "big": "这句换气，是谁的？",
     "rows": [("身体时间", "周杰伦那一次：气口、句长、滑音"),
              ("音色", "孙燕姿的模型：共振峰与谱包络"),
              ("在场的人", "没有")],
     "foot": "先听 8 秒：网页上 S 与 B 同步切换（web/index.html）",
     "notes": "0:10-0:40 播 B 的 8 秒，切 S 同一句，再切回。抛问题，不等答案。"},
    {"kind": "timeline",
     "title": "同一个动作，签字的对象换了三次",
     "items": [("1989", "《夕焼けの歌》变成两支粤语歌：买版权、重写词、重唱 —— 有人签字"),
               ("2023", "B 站「AI 孙燕姿」上千条翻唱，无人签字；孙燕姿写《我的 AI》"),
               ("2024", "北京互联网法院：声音权益及于 AI 生成声音，判据是「普通听众能否识别」"),
               ("2026", "Suno 自行封堵艺人模仿并加水印 —— 这次切断回路的是平台")],
     "notes": "0:40-1:40 串 W07 与监管线。四个年份各一句，慢。"},
    {"kind": "table",
     "title": "三个样本，一层之差",
     "head": ["样本", "身体时间", "音色", "关键数字"],
     "rows": [["S 周杰伦专辑", "周杰伦", "周杰伦", "基准 14 秒，59-73 s"],
              ["B B 站 AI 版", "周杰伦", "孙燕姿模型", "高 200.8 音分；短 100.1 秒"],
              ["Y 本地 So-VITS", "周杰伦", "本项目演唱者", "音高误差 3.1 音分；包络 r 0.931"]],
     "foot": "野生版已经「换皮不换身体时间」—— 第一层结论",
     "notes": "1:40-2:30 三行讲清：S 基准、B 野生、Y 可控。强调 200 音分与 100 秒。"},
    {"kind": "figure", "title": "音高：轨迹被搬走", "img": "layer_pitch.png", "wide": True,
     "caption": "Y 与 S 的误差中位 3.0 音分（r 0.938）。B 在固定时间轴上 r 0.568；下移 2 个半音后，配对误差中位 30.4 音分。",
     "notes": "2:30-4:00 指曲线：Y 几乎完全贴合 S。B 的偏差来自移调与剪辑，不是另一遍演唱。"},
    {"kind": "figure", "title": "时间：气口跟着源唱走", "img": "layer_timing.png", "wide": False,
     "caption": "B 的两段长窗需要不同偏移：25-70 s 对应 +0.74 s，105-180 s 对应 +100 s 量级。那 100 秒切在 B 的 70-105 秒之间。",
     "notes": "4:00-5:50 讲切点。阴影只是「连续检测不到基频」的候选空段，不等于换气。"},
    {"kind": "figure", "title": "音色：我们的假设被推翻了", "img": "layer_timbre.png", "wide": True,
     "caption": "4-8 kHz 占比：S 0.434% > B 0.173% > Y 0.105%。转换没有加高频，反而更少；谱平坦度与谐噪比同样不支持「金属伪影」。",
     "notes": "5:50-7:20 主动认错：预期加高频，数据不支持。诚实比漂亮值钱。"},
    {"kind": "closing",
     "big": "版权问「像不像」，\n但被挪走的是身体时间。",
     "body": "气口、句长、滑音属于某一次演唱，不属于作品。端到端生成连这一层也重写，从此没有可归因的表演。",
     "foot": "github.com/huaruoji/ucug2603-layerstrip　·　现场投票：web/index.html",
     "notes": "7:20-9:40 收尾，留提问时间。"},
]


def set_font(run, size, bold=False, color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = LATIN
    run.font.color.rgb = RGBColor.from_string(color)
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", EA)


def add_line(slide, x, y, w, h, text, size, bold=False, color=INK, line_spacing=1.0,
             space_after=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        r = p.add_run(); r.text = line
        set_font(r, size, bold, color)
    return box


def add_rule(slide, x, y, w, color=RULE, weight=0.75):
    ln = slide.shapes.add_connector(1, Inches(x), Inches(y), Inches(x + w), Inches(y))
    ln.line.color.rgb = RGBColor.from_string(color)
    ln.line.width = Pt(weight)


def fig_box(img, maxw, maxh):
    iw, ih = Image.open(img).size
    w = maxw
    h = w * ih / iw
    if h > maxh:
        h = maxh
        w = h * iw / ih
    return w, h


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]
    for s in SLIDES:
        sl = prs.slides.add_slide(blank)
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = RGBColor.from_string(PAPER)
        k = s["kind"]
        if k == "cover":
            add_line(sl, 1.0, 2.2, 11.3, 1.6, s["title"], 72, True)
            add_line(sl, 1.0, 3.95, 11.3, 0.6, s["sub"], 26, False, MUTED)
            add_rule(sl, 1.0, 5.0, 4.0, ACCENT, 2.0)
            add_line(sl, 1.0, 5.35, 11.3, 0.5, s["foot"], 14, False, MUTED)
        elif k == "statement":
            add_line(sl, 1.0, 1.1, 11.3, 1.4, s["big"], 46, True)
            y = 3.0
            for label, text in s["rows"]:
                add_line(sl, 1.0, y, 2.3, 0.5, label, 18, False, ACCENT)
                add_line(sl, 3.5, y - 0.05, 8.6, 0.6, text, 22, False)
                y += 1.0
            add_line(sl, 1.0, 6.65, 11.3, 0.4, s["foot"], 13, False, MUTED)
        elif k == "timeline":
            add_line(sl, 1.0, 0.85, 11.3, 0.9, s["title"], 34, True)
            y = 2.15
            for year, text in s["items"]:
                add_line(sl, 1.0, y, 1.6, 0.5, year, 24, True, ACCENT)
                add_line(sl, 2.7, y + 0.05, 9.6, 0.9, text, 19, False)
                y += 1.15
        elif k == "table":
            add_line(sl, 1.0, 0.85, 11.3, 0.9, s["title"], 34, True)
            cols = [1.0, 3.9, 6.0, 8.0]
            y = 2.2
            for i, head in enumerate(s["head"]):
                add_line(sl, cols[i], y, 2.4, 0.4, head, 14, True, MUTED)
            add_rule(sl, 1.0, y + 0.42, 11.3, ACCENT, 1.25)
            y += 0.66
            for row in s["rows"]:
                for i, cell in enumerate(row):
                    add_line(sl, cols[i], y, 2.7, 0.75, cell, 16, i == 0)
                y += 1.0
            add_line(sl, 1.0, 6.55, 11.3, 0.5, s["foot"], 14, False, ACCENT)
        elif k == "figure":
            add_line(sl, 1.0, 0.7, 11.3, 0.8, s["title"], 34, True)
            img = os.path.join(ASSETS, s["img"])
            w, h = fig_box(img, 11.3 if s.get("wide") else 9.6, 4.0)
            x = 1.0 + (11.3 - w) / 2
            sl.shapes.add_picture(img, Inches(x), Inches(1.6), Inches(w), Inches(h))
            add_line(sl, 1.0, 1.6 + h + 0.45, 11.3, 1.1, s["caption"], 15, False, MUTED,
                     line_spacing=1.3)
        elif k == "closing":
            add_line(sl, 1.0, 1.55, 11.0, 2.1, s["big"], 40, True, INK, line_spacing=1.3)
            add_line(sl, 1.0, 4.05, 10.6, 1.2, s["body"], 19, False, MUTED, line_spacing=1.35)
            add_rule(sl, 1.0, 5.95, 6.0, ACCENT, 2.0)
            add_line(sl, 1.0, 6.2, 11.3, 0.5, s["foot"], 14, False, MUTED)
        if s.get("notes"):
            sl.notes_slide.notes_text_frame.text = s["notes"]
    out = os.path.join(HERE, "ucug2603-layerstrip-deck.pptx")
    prs.save(out)
    print("wrote", out)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")


def build_html():
    pages = []
    for s in SLIDES:
        k = s["kind"]
        if k == "cover":
            body = ("<div class=cover-t>" + esc(s["title"]) + "</div><div class=cover-s>" +
                    esc(s["sub"]) + "</div><div class=rule></div><div class=coverfoot>" +
                    esc(s["foot"]) + "</div>")
        elif k == "statement":
            rows = "".join("<div class=row><div class=lab>" + esc(a) + "</div><div class=val>" +
                           esc(b) + "</div></div>" for a, b in s["rows"])
            body = ("<div class=big>" + esc(s["big"]) + "</div><div class=rows>" + rows +
                    "</div><div class=sfoot>" + esc(s["foot"]) + "</div>")
        elif k == "timeline":
            items = "".join("<div class=tl><div class=yr>" + esc(y) + "</div><div class=txt>" +
                            esc(t) + "</div></div>" for y, t in s["items"])
            body = "<div class=title>" + esc(s["title"]) + "</div><div class=timeline>" + items + "</div>"
        elif k == "table":
            head = "".join("<th>" + esc(h) + "</th>" for h in s["head"])
            rows = "".join("<tr>" + "".join(("<td class=k>" if i == 0 else "<td>") + esc(c) +
                                           "</td>" for i, c in enumerate(r)) + "</tr>" for r in s["rows"])
            body = ("<div class=title>" + esc(s["title"]) + "</div><table><tr>" + head + "</tr>" +
                    rows + "</table><div class=accentfoot>" + esc(s["foot"]) + "</div>")
        elif k == "figure":
            w = "11.3in" if s.get("wide") else "9.6in"
            body = ("<div class=title>" + esc(s["title"]) + "</div><div class=figwrap><img style='width:" +
                    w + "' src='assets/" + s["img"] + "'></div><div class=caption>" + esc(s["caption"]) + "</div>")
        else:
            body = ("<div class=closebig>" + esc(s["big"]) + "</div><div class=closebody>" +
                    esc(s["body"]) + "</div><div class=crule></div><div class=closefoot>" +
                    esc(s["foot"]) + "</div>")
        pages.append("<section class=slide>" + body + "</section>")
    html = """<!doctype html><html><head><meta charset=utf-8><style>
@page { size: 13.333in 7.5in; margin: 0 }
html,body{margin:0;padding:0;background:#FBFAF7;font-family:Arial,'Noto Sans CJK SC',sans-serif;color:#16181D}
.slide{width:13.333in;height:7.5in;position:relative;page-break-after:always;overflow:hidden}
.cover-t{position:absolute;left:1in;top:2.2in;font-size:72pt;font-weight:700}
.cover-s{position:absolute;left:1in;top:3.95in;font-size:26pt;color:#6B6B6B}
.rule{position:absolute;left:1in;top:5.0in;width:4in;height:3px;background:#A03A2A}
.coverfoot{position:absolute;left:1in;top:5.35in;font-size:14pt;color:#6B6B6B}
.big{position:absolute;left:1in;top:1.1in;font-size:46pt;font-weight:700}
.rows{position:absolute;left:1in;top:3.0in;width:11.3in}
.row{display:flex;align-items:baseline;margin-bottom:.5in}
.lab{width:2.5in;font-size:18pt;color:#A03A2A}
.val{font-size:22pt}
.sfoot{position:absolute;left:1in;top:6.65in;font-size:13pt;color:#6B6B6B}
.title{position:absolute;left:1in;top:.8in;font-size:34pt;font-weight:700}
.timeline{position:absolute;left:1in;top:2.1in;width:11.3in}
.tl{display:flex;align-items:baseline;margin-bottom:.5in}
.yr{width:1.7in;font-size:24pt;font-weight:700;color:#A03A2A}
.txt{width:9.6in;font-size:19pt}
table{position:absolute;left:1in;top:2.15in;border-collapse:collapse;width:11.3in}
th{text-align:left;font-size:14pt;color:#6B6B6B;padding-bottom:.1in;border-bottom:1.25px solid #A03A2A}
td{padding:.26in 0;font-size:16pt;vertical-align:top;border-bottom:1px solid #D9D5CC}
td.k{font-weight:700;width:3.1in}
.accentfoot{position:absolute;left:1in;top:6.55in;font-size:14pt;color:#A03A2A}
.figwrap{position:absolute;left:1in;top:1.6in;width:11.3in;text-align:center}
.figwrap img{display:block;margin:0 auto}
.caption{position:absolute;left:1in;top:6.2in;width:11.3in;font-size:15pt;color:#6B6B6B;line-height:1.35}
.closebig{position:absolute;left:1in;top:1.55in;width:11in;font-size:40pt;font-weight:700;line-height:1.3}
.closebody{position:absolute;left:1in;top:4.05in;width:10.6in;font-size:19pt;color:#6B6B6B;line-height:1.35}
.crule{position:absolute;left:1in;top:5.95in;width:6in;height:3px;background:#A03A2A}
.closefoot{position:absolute;left:1in;top:6.2in;font-size:14pt;color:#6B6B6B}
</style></head><body>""" + "".join(pages) + "</body></html>"
    out = os.path.join(HERE, "preview.html")
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out)


if __name__ == "__main__":
    build_pptx()
    build_html()
