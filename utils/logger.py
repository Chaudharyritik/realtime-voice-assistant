import sys, time

def log(tag: str, msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    sys.stdout.write(f"[{ts}] [{tag}] {msg}\n")
    sys.stdout.flush()
