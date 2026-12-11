from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os
import re
import tempfile
import uuid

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

# Formats not directly supported by ffmpeg codec name — fallback to mp3
UNSUPPORTED_CODECS = {'aif', 'alac', 'caf', 'dsf', 'dff', 'wv', 'tta'}


def detect_format(url):
    match = re.search(r'\.(' + '|'.join(VIDEO_FORMATS) + r')(\?|$|#)', url, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    return 'stream'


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

    codec = audio_fmt if audio_fmt not in UNSUPPORTED_CODECS else 'mp3'
    actual_fmt = codec

    try:
        # Use a unique temp directory per request to avoid file conflicts
        tmp_dir = tempfile.mkdtemp()
        uid = str(uuid.uuid4())[:8]
        out_template = os.path.join(tmp_dir, f'{uid}.%(ext)s')

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': out_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': codec,
                'preferredquality': '320',
            }],
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = re.sub(r'[^\w\s-]', '', info.get('title', 'audio')).strip()[:60]

        # Find the converted file in tmp_dir
        files = os.listdir(tmp_dir)
        if not files:
            return jsonify({'error': 'Conversion failed — no output file found'}), 500

        # Resolve and validate path stays within tmp_dir (prevent path traversal)
        safe_filename = os.path.basename(files[0])
        filepath = os.path.realpath(os.path.join(tmp_dir, safe_filename))
        if not filepath.startswith(os.path.realpath(tmp_dir)):
            return jsonify({'error': 'Invalid file path'}), 400
        download_name = f"{title}.{actual_fmt}"

        return send_file(
            filepath,
            as_attachment=True,
            download_name=download_name,
            mimetype='audio/mpeg'
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='127.0.0.1', port=port, debug=debug)
