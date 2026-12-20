# VoiceForge 🎙️

Free AI voiceover generator with 10 voice styles. Hindi & English neural voices, built with Flask and edge-tts. No login, no API key.

## Features

- 8 neural voices (Hindi, Indian English, US English, UK English)
- 10 styles: Normal, Horror (light and extreme), Whisper, Comedy, Cartoon, Kid, Anime, Narrator, Robot
- Fine-tune speed and pitch with sliders
- Preview in browser and download as MP3
- Shortcut: `Ctrl + Enter` to generate
- Built-in limits: 5000 characters per request, 10 requests per minute per visitor

## Run locally

```bash
git clone https://github.com/vikashkundara324-cmyk/voiceforge.git
cd voiceforge
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in your browser.

## Deploy online (Render, free plan)

1. Push this repo to GitHub.
2. On render.com: **New**, then **Web Service**, and pick this repo.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --timeout 120`
   - **Environment Variable:** `TRUST_PROXY` = `1`
4. Create the service. Render gives you a public link.

Free Render services sleep after 15 minutes without traffic, so the first visit can take about a minute.

## Settings (environment variables, all optional)

| Name | Default | Meaning |
|------|---------|---------|
| `MAX_CHARS` | 5000 | Max characters per request |
| `RATE_LIMIT` | 10 | Requests allowed per visitor per window |
| `RATE_WINDOW` | 60 | Window length in seconds |
| `TRUST_PROXY` | off | Set to `1` on hosting so the real visitor IP is used for rate limits |

## Project structure

```
voiceforge/
├── app.py            # Flask backend (/tts endpoint)
├── index.html        # Frontend UI
├── requirements.txt
└── README.md
```

## Tech stack

- Python, Flask, gunicorn
- [edge-tts](https://github.com/rany2/edge-tts)
- Vanilla HTML/CSS/JS
