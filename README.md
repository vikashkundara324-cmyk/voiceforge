# VoiceForge 🎙️

Free AI voiceover generator with 10 voice styles. Hindi & English neural voices, built with Flask and edge-tts. No login, no API key.

## Features

- 8 neural voices (Hindi, Indian English, US English, UK English)
- 10 styles: Normal, Horror (light and extreme), Whisper, Comedy, Cartoon, Kid, Anime, Narrator, Robot
- Fine-tune speed and pitch with sliders
- Preview in browser and download as MP3
- Shortcut: `Ctrl + Enter` to generate

## Setup

```bash
git clone https://github.com/vikashkundara324-cmyk/voiceforge.git
cd voiceforge
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in your browser.

## Project structure

```
voiceforge/
├── app.py            # Flask backend (/tts endpoint)
├── index.html        # Frontend UI
├── requirements.txt
└── README.md
```

## Tech stack

- Python, Flask, flask-cors
- [edge-tts](https://github.com/rany2/edge-tts)
- Vanilla HTML/CSS/JS

## Note

`app.py` runs with `debug=True`. Turn it off before deploying to production.
