import sys, numpy as np
sys.path.insert(0, "analysis")
from audio_io import decode
import librosa
SR = 16000
files = {"S_source": "audio/raw/s_source.m4a", "A_human": "audio/raw/a_human.m4a", "B_ai": "audio/raw/b_ai_sunyanzi.m4a"}
for name, p in files.items():
    y, _ = decode(p, SR)
    tempo, beats = librosa.beat.beat_track(y=y, sr=SR, hop_length=512, trim=False)
    chroma = librosa.feature.chroma_cqt(y=y, sr=SR).mean(axis=1)
    key = int(np.argmax(chroma))
    names = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
    onset_env = librosa.onset.onset_strength(y=y, sr=SR)
    print("%-9s dur %5.1fs  tempo %6.1f BPM  beats %4d  key~%s  onset_rate %.2f/s" % (
        name, len(y)/SR, float(np.atleast_1d(tempo)[0]), len(beats), names[key],
        len(librosa.onset.onset_detect(onset_envelope=onset_env, sr=SR))/(len(y)/SR)))
