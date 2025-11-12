import queue, json, os
import sounddevice as sd
import vosk
from utils.logger import log
class VoskStreamer:
    def __init__(self, model_path: str, samplerate=16000, device=None):
        if not os.path.isdir(model_path):
            raise RuntimeError(f"Vosk model not found at {model_path}")
        self.q = queue.Queue()
        self.samplerate = samplerate
        self.model = vosk.Model(model_path)
        self.rec = vosk.KaldiRecognizer(self.model, samplerate)
        self.device = device
    def _callback(self, indata, frames, time_, status):
        if status:
            log("STT", f"status: {status}")
        self.q.put(bytes(indata))
    def listen(self):
        with sd.RawInputStream(samplerate=self.samplerate, blocksize=8000, device=self.device,
                               dtype='int16', channels=1, callback=self._callback):
            log("STT", "listening... (Ctrl+C to stop)")
            while True:
                data = self.q.get()
                if self.rec.AcceptWaveform(data):
                    res = json.loads(self.rec.Result())
                    txt = res.get("text", "").strip()
                    if txt:
                        log("STT", f"text: {txt}")
                        yield txt
                else:
                    partial = json.loads(self.rec.PartialResult()).get("partial", "")
                    if partial:
                        log("STT", f"partial: {partial}")
    def close(self):
        pass
