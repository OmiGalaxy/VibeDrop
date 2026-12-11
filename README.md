# 🎵 VibeDrop — Video to Audio Converter

A modern web app that converts any video URL (YouTube, Vimeo, TikTok, Instagram, and more) into your desired audio format.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-3.1-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

- 🔗 Paste any video URL from 100+ platforms
- 🎧 Convert to 23 audio formats — MP3, WAV, FLAC, AAC, OGG, OPUS, M4A, and more
- 📹 Detects video format from URL automatically
- ⚡ Fast conversion using yt-dlp + ffmpeg
- 🎨 Modern + vintage animated UI

## 🎬 Supported Video Sources

YouTube, Vimeo, TikTok, Instagram, Twitter/X, Facebook, Dailymotion, Twitch, Reddit, SoundCloud, and direct video file URLs (.mp4, .mkv, .avi, .mov, etc.)

## 🎵 Supported Output Audio Formats

MP3, WAV, AAC, FLAC, WMA, OGG, M4A, AIFF, AIF, ALAC, AMR, OPUS, AU, AC3, DTS, CAF, APE, WV, TTA

## 🚀 Run Locally

### Requirements
- Python 3.12+
- ffmpeg installed on your system → [ffmpeg.org](https://ffmpeg.org/download.html)

### Steps

```bash
git clone https://github.com/OmiGalaxy/vibedrop.git
cd vibedrop
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## 🌐 Deploy on Render

1. Fork this repo
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your forked repo
4. Render auto-detects `render.yaml` and deploys with ffmpeg ✅

## 🛠 Tech Stack

- **Backend:** Python, Flask, yt-dlp
- **Audio Processing:** ffmpeg
- **Frontend:** Vanilla HTML/CSS/JS with Orbitron font

## 📄 License

MIT License — free to use, modify, and distribute.

---

Made with ❤️ by [OmiGalaxy](https://github.com/OmiGalaxy)
