"""Build the 8-slide deck (pptx) and an HTML preview from one spec."""
import json
import os
from pathlib import Path

import cairosvg
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = Path(HERE).parent
OUT = ROOT / "out"
ASSETS = OUT / "slides-assets"

INK = "16181D"; PAPER = "FBFAF7"; ACCENT = "A03A2A"; MUTED = "6B6B6B"; RULE = "D9D5CC"
LATIN = "Arial"; EA = "Noto Sans CJK SC"
W, H = 13.333, 7.5

def load_live_rows():
    measurements = json.loads((ROOT / "results/live_2007_flac_comparison.json").read_text())
    rows = []
    for row in measurements["checks"]:
        if row["alignment_input"] != "vocal":
            continue
        left, right = row["b_window_s"]
        studio = row["candidates"]["studio_2005"]
        live = row["candidates"]["live_2007_flac"]
        onsets = [x["voiced_onsets"] for x in (studio, live)]
        rows.append([
            f"{left}–{right} 秒",
            f'{studio["common_voiced_pearson_r_midi"]:.3f}',
            f'{live["common_voiced_pearson_r_midi"]:.3f}',
            " / ".join(f'{x["pairs"]}/{x["ai_count"]}' for x in onsets),
        ])
    if len(rows) != 2:
        raise ValueError("Expected both published FLAC analysis windows")
    return rows


def render_figures():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for stem in ("layer_pitch", "layer_timing", "layer_timbre"):
        svg = ROOT / "figures" / f"{stem}.svg"
        cairosvg.svg2png(url=str(svg), write_to=str(ASSETS / f"{stem}.png"),
                         output_width=1920, background_color="#ffffff")


SLIDES = [
    {"kind": "cover",
     "title": "谁在换气？",
     "sub": "《发如雪》里，音高、时间与音色各归谁？",
     "foot": "UCUG2603 东亚流行音乐 · 期末项目 · 2026 年 12 月 3 日",
     "notes": "0:00–0:40。播放网页里的 B 约 8 秒后提出问题。正式盲听应在听众接触有标签的样本前收集。"},
    {"kind": "timeline",
     "title": "从粤语改编到平台传播",
     "items": [("1989", "近藤真彦的一首歌，进入《千千闋歌》和《夕陽之歌》的不同演唱。"),
               ("2023", "B 站版本用「AI 孙燕姿」命名，孙燕姿在《我的 AI》回应。"),
               ("2024", "北京互联网法院在 AI 声音案中讨论听众能否识别当事人的声音。"),
               ("2026", "Suno 发布限制模仿艺人及标记生成内容的原则。")],
     "notes": "0:40–1:40。借 W07 解释改编与重录，借 W10 解释传播路径。艺人的名称、实际源录音与平台可以分属不同环节。"},
    {"kind": "statement",
     "big": "同一句《发如雪》，三条人声",
     "rows": [("S · 专辑", "周杰伦 2005 年录音。"),
              ("B · B 站", "公开流通的「AI 孙燕姿」版。"),
              ("Y · 实验", "同一段 S，转换成团队成员的音色。")],
     "foot": "每条 14 秒。Y 使用 So-VITS-SVC 第 300 步模型，保持原调。",
     "notes": "1:40–2:25。介绍三条干声。B 的上传标签和模型设置来自不同证据，模型具体来源未知。"},
    {"kind": "table",
     "title": "B 更接近专辑里的那一遍",
     "head": ["B 的时间窗", "专辑 F0 r", "现场 F0 r", "音头配对（专辑／现场）"],
     "rows": load_live_rows(),
     "foot": "同一歌手、同一首歌。两份候选均用分离人声检索整轨。",
     "notes": "2:25–3:40。现场版换用核验过的 JVR 无损发行录音。两个窗口均以三轨共同有声帧比较音高，以 ±100 ms 窗比较音头。混音对齐也给出相同排序。"},
    {"kind": "figure", "title": "转换后仍保留了音高轨迹", "img": "layer_pitch.png", "wide": True,
     "caption": "Y 相对 S 的 F0 中位绝对误差为 3.0 音分。B 在这句中高约 2 个半音，图中已下移。",
     "notes": "3:40–4:45。讲 Y 的已知输入与基频条件。B 的课堂窗与前一页长窗使用不同设置，各自注明。"},
    {"kind": "figure", "title": "停顿位置接近，边界有偏移", "img": "layer_timing.png", "wide": False,
     "caption": "阴影是检测不到基频的候选段。长窗内，B 约 27%–31% 的发声音头在 ±20 ms 内配对。",
     "notes": "4:45–6:00。播时间图中的局部。阴影还可能是停顿或清辅音。B 的两个长窗需要不同偏移，支持剪辑解释，具体接点待核对。"},
    {"kind": "figure", "title": "这一句里的高频占比下降", "img": "layer_timbre.png", "wide": True,
     "caption": "4–8 kHz 功率占比为 S 0.434%、B 0.173%、Y 0.105%。频谱差异还可能来自编码和分离。",
     "notes": "6:00–7:15。打开 4 kHz 高通示范。说明这段的高频结果未支持原假设。音色归属另由听者判断，模型效应需用自转换和旁路控制。"},
    {"kind": "closing",
     "big": "屏幕上的名字\n对应歌声里的哪一层？",
     "body": "专辑提供了一遍具体演唱的音高与时间轨迹。\n三段盲听分别记录听众听成谁、依据是什么。",
     "foot": "课程仓库与离线演示 · GitHub / ucug2603-layerstrip",
     "notes": "7:15–9:40。展示盲听入口和会话 CSV。开场已经播放过带身份提示的听众，只参加课堂演示，另行记录。最终报告只填入实际采集的结果。"},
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
            link = add_line(sl, 1.0, 6.2, 11.3, 0.5, s["foot"], 14, False, MUTED)
            link.text_frame.paragraphs[0].runs[0].hyperlink.address = "https://github.com/huaruoji/ucug2603-layerstrip"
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
                    w + "' src='slides-assets/" + s["img"] + "'></div><div class=caption>" + esc(s["caption"]) + "</div>")
        else:
            body = ("<div class=closebig>" + esc(s["big"]) + "</div><div class=closebody>" +
                    esc(s["body"]) + "</div><div class=crule></div><div class=closefoot>" +
                    ("<a href='https://github.com/huaruoji/ucug2603-layerstrip'>" + esc(s["foot"]) + "</a>") +
                    "</div>")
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
.figwrap img{display:block;margin:0 auto;max-height:4in;object-fit:contain}
.caption{position:absolute;left:1in;top:6.2in;width:11.3in;font-size:15pt;color:#6B6B6B;line-height:1.35}
.closebig{position:absolute;left:1in;top:1.55in;width:11in;font-size:40pt;font-weight:700;line-height:1.3}
.closebody{position:absolute;left:1in;top:4.05in;width:10.6in;font-size:19pt;color:#6B6B6B;line-height:1.35}
.crule{position:absolute;left:1in;top:5.95in;width:6in;height:3px;background:#A03A2A}
.closefoot{position:absolute;left:1in;top:6.2in;font-size:14pt;color:#6B6B6B}
</style></head><body>""" + "".join(pages) + "</body></html>"
    out = OUT / "classroom-slides-v3.html"
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out)


if __name__ == "__main__":
    render_figures()
    build_pptx()
    build_html()
