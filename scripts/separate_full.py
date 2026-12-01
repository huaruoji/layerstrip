import sys, os, subprocess, time
sys.path.insert(0, "analysis")
from audio_io import decode
import soundfile as sf

os.makedirs("work/full", exist_ok=True)
os.makedirs("work/stems", exist_ok=True)
for name in ["s_source", "b_ai_sunyanzi", "a_human"]:
    wav = "work/full/%s.wav" % name
    if not os.path.exists(wav):
        x, sr = decode("audio/raw/%s.m4a" % name, 44100)
        sf.write(wav, x, sr)
        print("decoded", wav, "%.1fs" % (len(x)/sr), flush=True)
    out = "work/stems/htdemucs/%s/vocals.wav" % name
    if os.path.exists(out):
        print("skip", name, flush=True); continue
    t0 = time.time()
    subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs",
                    "--two-stems=vocals", "-o", "work/stems", wav],
                   check=True, capture_output=True)
    print("separated", name, "in %.1f min" % ((time.time()-t0)/60), flush=True)
print("ALL DONE", flush=True)
