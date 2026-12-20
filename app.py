import os, re, uuid
from flask import Flask, request, send_file, jsonify, after_this_request
from flask_cors import CORS
import asyncio
import edge_tts

app = Flask(__name__)
CORS(app)

def signed(value, unit, default):
    m = re.match(r"^\s*([+-]?\d+)", str(value or ""))
    if not m:
        return default
    n = int(m.group(1))
    return ("+" if n >= 0 else "") + str(n) + unit

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    voice = data.get("voice", "hi-IN-MadhurNeural")
    rate = signed(data.get("rate", "+0%"), "%", "+0%")
    pitch = signed(data.get("pitch", "+0Hz"), "Hz", "+0Hz")
    volume = signed(data.get("volume", "+0%"), "%", "+0%")

    if not text:
        return jsonify({"error": "Text khaali hai!"}), 400

    out = f"tmp_{uuid.uuid4().hex}.mp3"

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
    app.run(debug=True, port=5000)
