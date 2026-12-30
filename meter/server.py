"""Run the Language Cost Meter on your own computer, with live counts for your own text.

    pip install anthropic
    python meter/server.py        then open http://localhost:8765

Counting is free, but it needs a Claude Console sign-in (`ant auth login`) or ANTHROPIC_API_KEY.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import anthropic

PORT = 8765
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
MODELS = {"newer": "claude-opus-5-6", "older": "claude-opus-4-6"}
PROBES = [".", ".", "。"]  # one-token texts that reveal the message overhead
MAX_CHARS = 20_000
client = anthropic.Anthropic()


def count(model, text):
    return client.messages.count_tokens(
        model=model, messages=[{"role": "user", "content": text}]
    ).input_tokens


def count_all(texts):
    """[English, Thai, Chinese] -> {"newer": [n, n, n], "older": [n, n, n]}; None for an empty box."""
    def one(job):
        model, i = job
        if not texts[i].strip():
            return None
        return count(model, texts[i]) - (count(model, PROBES[i]) - 1)

    jobs = [(m, i) for m in MODELS.values() for i in range(3)]
    with ThreadPoolExecutor(6) as pool:
        got = list(pool.map(one, jobs))
    return {"newer": got[:3], "older": got[3:]}


class Handler(SimpleHTTPRequestHandler):
    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/count":
            return self.reply(200, {"live": True})
        super().do_GET()

    def do_POST(self):
        # Only this page may use the sign-in, not another site open in the browser.
        origin = self.headers.get("Origin", "")
        if self.headers.get("Host") not in HOSTS or origin.removeprefix("http://") not in HOSTS:
            return self.reply(403, {"error": "Open the meter at http://localhost:8765."})
        if self.path != "/count":
            return self.reply(404, {"error": "Not found."})
        try:
            texts = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 400_000)))["texts"]
            assert len(texts) == 3 and all(isinstance(t, str) and len(t) <= MAX_CHARS for t in texts)
        except (KeyError, TypeError, ValueError, AssertionError):
            return self.reply(400, {"error": f"Send three texts of up to {MAX_CHARS:,} characters each."})
        try:
            self.reply(200, count_all(texts))
        except anthropic.APIStatusError as e:
            self.reply(502, {"error": f"Claude's API answered {e.status_code}. Check your sign-in and credits."})
        except (anthropic.AnthropicError, TypeError):
            self.reply(502, {"error": "Couldn't reach Claude's API. Check your sign-in and connection."})


if __name__ == "__main__":
    here = Path(__file__).parent
    print(f"Language Cost Meter: http://localhost:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=str(here))).serve_forever()
