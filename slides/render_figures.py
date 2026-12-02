"""Render the three SVG figures to high-resolution trimmed PNGs."""
import os, subprocess, tempfile
from PIL import Image
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "slides", "assets")
os.makedirs(OUT, exist_ok=True)
FIGS = {"layer_pitch": 2400, "layer_timing": 2400, "layer_timbre": 2400}

for name, target_w in FIGS.items():
    svg = os.path.join(ROOT, "figures", name + ".svg")
    raw = os.path.join(OUT, name + "_raw.png")
    out = os.path.join(OUT, name + ".png")
    wrap = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    wrap.write("<!doctype html><body style='margin:0;background:#fff'>"
               "<img src='file://" + svg + "' style='width:" + str(target_w) + "px;display:block'></body>")
    wrap.close()
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu",
                    "--hide-scrollbars", "--window-size=%d,3000" % target_w,
                    "--screenshot=" + raw, "file://" + wrap.name],
                   check=True, capture_output=True)
    os.unlink(wrap.name)
    im = Image.open(raw).convert("RGB")
    a = np.asarray(im)
    mask = (a < 245).any(axis=2)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        raise SystemExit("empty render: " + name)
    pad = 16
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad),
           min(im.width, xs.max() + pad), min(im.height, ys.max() + pad))
    im.crop(box).save(out)
    os.remove(raw)
    print(name, "->", Image.open(out).size)
