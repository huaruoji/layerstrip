"""Scorecard figure: five AI-ness dimensions, one survives."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False
from matplotlib.patches import Rectangle

INK = "#16181D"; ACCENT = "#A03A2A"; MUTED = "#6B6B6B"; PAPER = "#FBFAF7"; OK = "#2F6B4F"

rows = [
    ("辅音→元音边缘锐度", "×", "Y 反而更锐，方向相反"),
    ("吸气相对电平", "×", "差 0.7–1.8 dB，噪声级"),
    ("元音内谱包络变化", "✓", "两个转换样本都更慢（−17% / −71%）"),
    ("局部发声失败", "×", "没有新增瑕疵；B 比真唱更少"),
    ("共振峰转移", "?", "元音内容不匹配，不可测"),
]

fig, ax = plt.subplots(figsize=(11.3, 4.4), dpi=200)
fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
ax.set_xlim(0, 10); ax.set_ylim(0, len(rows) + 0.6)
ax.axis("off")

for i, (name, mark, note) in enumerate(rows):
    y = len(rows) - i - 0.5
    color = OK if mark == "✓" else (ACCENT if mark == "?" else MUTED)
    ax.text(0.05, y, mark, fontsize=26, color=color, va="center", ha="left", fontweight="bold")
    ax.text(0.6, y, name, fontsize=15, color=INK, va="center", ha="left")
    ax.text(4.6, y, note, fontsize=13, color=MUTED, va="center", ha="left")
    ax.plot([0, 9.9], [y - 0.42, y - 0.42], color="#D9D5CC", lw=0.8)

ax.text(0.05, len(rows) + 0.15, "五个维度，只找到一条", fontsize=17, color=INK, fontweight="bold")
ax.text(0.05, -0.05, "✓ 唯一候选签名；仍缺自转换对照，尚不能归因于模型",
        fontsize=12, color=ACCENT, va="top")
fig.tight_layout()
fig.savefig("figures/ai_ness_scorecard.png", facecolor=PAPER)
print("wrote figures/ai_ness_scorecard.png")
