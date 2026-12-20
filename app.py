import os, re, uuid, time, asyncio, tempfile, threading
from collections import defaultdict, deque

from flask import Flask, request, send_file, jsonify, after_this_request
import edge_tts

BASE = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024  # 100 KB se badi request band

# Online hosting (Render wagairah) proxy ke peeche chalti hai. Tab asli visitor ka IP
# "X-Forwarded-For" header me aata hai. Hosting par TRUST_PROXY=1 set karo.
if os.environ.get("TRUST_PROXY") == "1":
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

# ---------------------------------------------------------------- limits
# Login nahi hai, isliye bina rok-tok ke koi bhi server ka misuse na kar sake.
MAX_CHARS = int(os.environ.get("MAX_CHARS", "5000"))       # ek baar me max characters
RATE_LIMIT = int(os.environ.get("RATE_LIMIT", "10"))       # ek IP se kitni requests...
RATE_WINDOW = int(os.environ.get("RATE_WINDOW", "60"))     # ...itne seconds me

_hits = defaultdict(deque)
_lock = threading.Lock()


def too_many_requests(ip):
    now = time.time()
    with _lock:
        if len(_hits) > 10000:  # purane IPs ka kachra saaf
            for k in [k for k, q in _hits.items() if not q or now - q[-1] > RATE_WINDOW]:
                del _hits[k]
        q = _hits[ip]
        while q and now - q[0] > RATE_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            return True
        q.append(now)
        return False


def signed(value, unit, default):
    m = re.match(r"^\s*([+-]?\d+)", str(value or ""))
    if not m:
        return default
    n = int(m.group(1))
    return ("+" if n >= 0 else "") + str(n) + unit


@app.route("/")
def home():
    return send_file(os.path.join(BASE, "index.html"))


@app.route("/health")
def health():
    return "ok"  # hosting ye check karti hai ki server zinda hai ya nahi


@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    voice = str(data.get("voice") or "hi-IN-MadhurNeural")
    rate = signed(data.get("rate", "+0%"), "%", "+0%")
    pitch = signed(data.get("pitch", "+0Hz"), "Hz", "+0Hz")
    volume = signed(data.get("volume", "+0%"), "%", "+0%")

    if not text:
        return jsonify({"error": "Text khaali hai!"}), 400
    if len(text) > MAX_CHARS:
        return jsonify({"error": f"Text bahut lamba hai. Ek baar me max {MAX_CHARS} characters."}), 400
    if not re.match(r"^[A-Za-z]{2,3}-[A-Za-z]{2,4}-[A-Za-z]+Neural$", voice):
        return jsonify({"error": "Voice ka naam galat hai"}), 400
    if too_many_requests(request.remote_addr or "unknown"):
        return jsonify({"error": f"Bahut zyada requests. {RATE_WINDOW} second baad phir try karo."}), 429

    out = os.path.join(tempfile.gettempdir(), f"tmp_{uuid.uuid4().hex}.mp3")

    async def generate():
        await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume).save(out)

    try:
        asyncio.run(generate())
    except Exception as e:
        if os.path.exists(out):
            os.remove(out)
        return jsonify({"error": f"{type(e).__name__}: {e}"}), 500

    resp = send_file(out, mimetype="audio/mpeg",
                     as_attachment=True, download_name="voiceover.mp3")

    @after_this_request
    def cleanup(response):
        try:
            os.remove(out)
        except Exception:
            pass
        return response

    return resp


if __name__ == "__main__":
    # Sirf apne computer par chalane ke liye. Online hosting par gunicorn use hota hai
    # (ye block wahan chalta hi nahi).
    app.run(debug=os.environ.get("DEBUG", "1") == "1", port=5000)
