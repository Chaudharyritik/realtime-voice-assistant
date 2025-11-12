# unified_twilio_server.py
from flask import Flask, request, Response
from flask_sock import Sock
import json, base64, os
from utils.logger import log
from tts_coqui import synth_to_wav
from llm_groq import chat_llm

app = Flask(__name__)
sock = Sock(app)

@app.route("/voice", methods=["POST"])
def voice_webhook():
    """Twilio hits this when a call starts."""
    # This uses the same domain/port, no second tunnel needed
    wss_url = f"wss://{request.host}/stream"
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Start>
    <Stream url="{wss_url}" />
  </Start>
  <Say>Hello! You are now connected to your AI assistant.</Say>
  <Pause length="60" />
</Response>"""
    return Response(twiml, mimetype="text/xml")

# ---------- WebSocket endpoint ----------
@sock.route("/stream")
def stream(ws):
    log("WS", "Twilio connected via WebSocket (single-port mode)")
    try:
        while True:
            msg = ws.receive()
            if not msg:
                break
            data = json.loads(msg)
            event = data.get("event")
            if event == "start":
                log("WS", "stream started")
            elif event == "media":
                # decode audio if you need to process it
                _ = base64.b64decode(data["media"]["payload"])
            elif event == "stop":
                log("WS", "stream stopped")
                break
    except Exception as e:
        log("WS", f"error: {e}")

    # simple test voice reply
    wav = synth_to_wav("Hello, the single-port Twilio connection works perfectly.")
    log("TTS", f"Saved TTS file: {wav}")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"✅ Flask+WS running on http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port)
