from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os
import re

app = Flask(__name__)

VIDEO_FORMATS = [
    'mp4','avi','mkv','mov','wmv','flv','webm','mpeg','mpg',
    '3gp','m4v','ts','mts','m2ts','vob','ogv','rm','rmvb',
    'asf','f4v','mxf','divx'
]

AUDIO_FORMATS = [
    'mp3','wav','aac','flac','wma','ogg','m4a','aiff','aif',
    'alac','amr','opus','au','ac3','dts','caf','ape','wv','tta'
]

DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "VideoToAudio")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def detect_format(url):
    match = re.search(r'\.(' + '|'.join(VIDEO_FORMATS) + r')(\?|$|#)', url, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    # For platforms like YouTube, Vimeo etc — no extension in URL
    return "stream"


@app.route('/')
def index():
    return render_template('index.html', audio_formats=AUDIO_FORMATS)


@app.route('/detect', methods=['POST'])
def detect():
    url = request.json.get('url', '').strip()
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    fmt = detect_format(url)
    return jsonify({'detected': fmt, 'audio_formats': AUDIO_FORMATS})


@app.route('/download', methods=['POST'])
def download():
    url = request.json.get('url', '').strip()
    audio_fmt = request.json.get('format', 'mp3').lower()

    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    if audio_fmt not in AUDIO_FORMATS:
        return jsonify({'error': 'Unsupported audio format'}), 400

    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': audio_fmt if audio_fmt not in ['aif','alac','caf','dsf','dff','wv','tta'] else 'mp3',
                'preferredquality': '320',
            }],
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'audio')

        # Find the downloaded file
        for f in os.listdir(DOWNLOAD_DIR):
            if title[:20].replace('/', '_') in f or f.endswith(f'.{audio_fmt}'):
                filepath = os.path.join(DOWNLOAD_DIR, f)
                return send_file(filepath, as_attachment=True, download_name=f)

        return jsonify({'error': 'File not found after download'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
