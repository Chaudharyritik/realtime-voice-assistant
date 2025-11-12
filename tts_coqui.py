import os, time, pathlib, subprocess, sys
from utils.logger import log
def synth_to_wav(text: str, out_dir="out", model="tts_models/en/ljspeech/tacotron2-DDC"):
    pathlib.Path(out_dir).mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%d_%H-%M-%S")
    out_path = f"{out_dir}/tts_{ts}.wav"
    cmd = ["tts", "--text", text, "--out_path", out_path, "--model_name", model]
    log("TTS", f"running: {' '.join(cmd)}")
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        log("TTS", f"Coqui CLI failed: {e}")
        raise
    log("TTS", f"saved to {out_path}")
    return out_path
def play_wav(path):
    try:
        if sys.platform.startswith("darwin"):
            subprocess.Popen(["afplay", path])
        elif sys.platform.startswith("linux"):
            subprocess.Popen(["aplay", path])
        elif sys.platform.startswith("win"):
            subprocess.Popen(["powershell", "-c", f"(New-Object Media.SoundPlayer '{path}').PlaySync();"])
        else:
            log("TTS", "Unknown OS – please open the wav manually.")
    except Exception as e:
        log("TTS", f"playback failed: {e}")
