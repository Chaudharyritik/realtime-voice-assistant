import os, requests, json, time
from utils.logger import log
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
def chat_llm(messages, model=None, temperature=0.6):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY missing")
    model = model or os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": messages, "temperature": temperature}
    t0 = time.time()
    r = requests.post(GROQ_URL, headers=headers, data=json.dumps(payload), timeout=30)
    dur = (time.time() - t0)*1000
    if r.status_code != 200:
        log("LLM", f"HTTP {r.status_code}: {r.text}")
        raise RuntimeError(f"Groq error: {r.text}")
    data = r.json()
    content = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    log("LLM", f"completed in {dur:.0f} ms; usage={usage}")
    return content
