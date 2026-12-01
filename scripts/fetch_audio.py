#!/usr/bin/env python3
"""Fetch audio locally (never committed) and record a manifest."""
import argparse, json, os, subprocess, sys

CLIPS = {
    "s_source": {"url": "https://www.bilibili.com/video/BV1isUwB9EaF", "note": "source performance"},
    "a_human": {"url": "https://www.bilibili.com/video/BV1Em411m7Sh", "note": "human cover"},
    "b_ai_sunyanzi": {"url": "https://www.bilibili.com/video/BV1yv4y1H7wz",
                      "note": "AI Sun Yanzi cover of Fa Ru Xue (201 s, uploader 陈墨瞳1995)"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True, choices=sorted(CLIPS))
    ap.add_argument("--out", default="audio/raw")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    url = CLIPS[a.id]["url"]
    if url == "REPLACE":
        sys.exit("set the URL for " + a.id + " in scripts/fetch_audio.py first")
    subprocess.run([sys.executable, "-m", "yt_dlp", "-f", "bestaudio", "--no-warnings",
                    "-o", os.path.join(a.out, a.id + ".%(ext)s"), url], check=True)
    manifest = os.path.join("data", "manifest.json")
    os.makedirs("data", exist_ok=True)
    data = json.load(open(manifest)) if os.path.exists(manifest) else {}
    data[a.id] = {"url": url, "note": CLIPS[a.id]["note"]}
    json.dump(data, open(manifest, "w"), indent=2, ensure_ascii=False)
    print("fetched", a.id, "->", manifest)


if __name__ == "__main__":
    main()
