"""Decode any audio file to mono float32 with the bundled ffmpeg (no system deps)."""
import os, subprocess, tempfile


def decode(path, sr=16000):
    import imageio_ffmpeg, soundfile as sf
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", path,
                    "-ac", "1", "-ar", str(sr), tmp.name], check=True)
    x, _ = sf.read(tmp.name, dtype="float32")
    os.unlink(tmp.name)
    return x, sr


def decode_window(path, start_s, dur_s, sr=16000):
    """Decode only [start_s, start_s+dur_s]."""
    import imageio_ffmpeg, soundfile as sf
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    subprocess.run([ff, "-y", "-loglevel", "error", "-ss", str(start_s), "-t", str(dur_s),
                    "-i", path, "-ac", "1", "-ar", str(sr), tmp.name], check=True)
    x, _ = sf.read(tmp.name, dtype="float32")
    os.unlink(tmp.name)
    return x, sr
