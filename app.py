import os, signal, sys
from dotenv import load_dotenv
from utils.logger import log
from stt_vosk import VoskStreamer
from llm_groq import chat_llm
from tts_coqui import synth_to_wav, play_wav
from intent import parse_meeting_intent
from calcom import create_booking
load_dotenv()
MODEL_DIR = os.getenv("VOSK_MODEL_DIR", "models/vosk-model-small-en-us-0.15")
TZ = os.getenv("TIMEZONE", "Asia/Kolkata")
EVENT_TYPE_ID = int(os.getenv("CALCOM_EVENT_TYPE_ID", "0") or "0")
def handle_sigint(sig, frame):
    log("SYS", "exiting...")
    sys.exit(0)
signal.signal(signal.SIGINT, handle_sigint)
def main():
    llm_sysmsg = {"role": "system", "content": "You are a concise voice assistant. Keep answers short."}
    messages = [llm_sysmsg]
    stt = VoskStreamer(MODEL_DIR)
    for text in stt.listen():
        intent = parse_meeting_intent(text, TZ)
        if intent and EVENT_TYPE_ID:
            dt = intent["start_dt"]
            start_iso = dt.isoformat()
            name = intent["name"]
            email = intent["email"] or "guest@example.com"
            try:
                data = create_booking(name, email, start_iso, EVENT_TYPE_ID, TZ)
                confirm = f"Done. I scheduled a meeting for {name} at {dt.strftime('%Y-%m-%d %I:%M %p')}."
                log("ACTION", "scheduled meeting successfully")
                wav = synth_to_wav(confirm)
                play_wav(wav)
            except Exception as e:
                err = f"I couldn't schedule the meeting: {e}"
                log("ACTION", f"failed: {e}")
                wav = synth_to_wav(err)
                play_wav(wav)
            continue
        messages.append({"role": "user", "content": text})
        try:
            reply = chat_llm(messages)
        except Exception as e:
            reply = f"Sorry, the language model call failed: {e}"
        messages.append({"role": "assistant", "content": reply})
        log("LLM", f"reply: {reply}")
        try:
            wav = synth_to_wav(reply)
            play_wav(wav)
        except Exception as e:
            log("TTS", f"failed: {e}")
if __name__ == "__main__":
    main()
