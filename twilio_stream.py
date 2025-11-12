# twilio_stream.py
import asyncio, json, base64
import websockets
from utils.logger import log
from stt_vosk import VoskStreamer
from llm_groq import chat_llm
from tts_coqui import synth_to_wav
import subprocess

async def handle_connection(websocket):
    log("WS", "Twilio connected via WebSocket")
    for_model = "models/vosk-model-small-en-us-0.15"

    async for msg in websocket:
        data = json.loads(msg)
        if data["event"] == "start":
            log("WS", "stream started")
        elif data["event"] == "media":
            # Audio data arrives here as base64 chunks
            audio_chunk = base64.b64decode(data["media"]["payload"])
            # You can buffer these chunks and process with Vosk if desired
        elif data["event"] == "stop":
            log("WS", "stream stopped")
            break

    # Example: send a test reply voice back to Twilio
    wav = synth_to_wav("Hello, I am your AI assistant connected via Twilio.")
    log("TTS", f"Created reply file {wav}")

async def main():
    async with websockets.serve(handle_connection, "0.0.0.0", 8080, subprotocols=["binary"]):
        print("✅ Listening for Twilio WebSocket streams on ws://0.0.0.0:8080/stream")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())
