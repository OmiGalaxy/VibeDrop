from flask import Flask, request, jsonify, send_file, Response
import yt_dlp
import os
import re
import tempfile
import uuid

app = Flask(__name__)

AUDIO_FORMATS = [
    'mp3','wav','aac','flac','wma','ogg','m4a','aiff','aif',
    'alac','amr','opus','au','ac3','dts','caf','ape','wv','tta'
]

UNSUPPORTED_CODECS = {'aif','alac','caf','wv','tta'}

VIDEO_FORMATS = [
    'mp4','avi','mkv','mov','wmv','flv','webm','mpeg','mpg',
    '3gp','m4v','ts','mts','m2ts','vob','ogv','rm','rmvb','asf','f4v','mxf','divx'
]

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>VibeDrop - Video to Audio</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d0d0d;color:#eee;font-family:Arial,sans-serif;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:20px}
h1{font-size:2.2rem;color:#f5c518;margin-bottom:6px;text-align:center}
p.sub{color:#888;margin-bottom:30px;text-align:center;font-size:.95rem}
.box{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:14px;padding:30px;width:100%;max-width:620px}
label{display:block;font-size:.8rem;color:#aaa;margin-bottom:6px;text-transform:uppercase;letter-spacing:1px}
input[type=url]{width:100%;padding:12px 14px;background:#111;border:1px solid #333;border-radius:8px;color:#eee;font-size:1rem;outline:none;margin-bottom:20px}
input[type=url]:focus{border-color:#f5c518}
.fmt-label{font-size:.8rem;color:#aaa;margin-bottom:10px;text-transform:uppercase;letter-spacing:1px}
.formats{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:24px}
.fmt{padding:6px 12px;border:1px solid #333;border-radius:6px;background:#111;color:#aaa;cursor:pointer;font-size:.8rem;transition:all .2s}
.fmt:hover{border-color:#f5c518;color:#f5c518}
.fmt.active{background:#f5c518;color:#000;border-color:#f5c518;font-weight:bold}
button.dl{width:100%;padding:14px;background:#f5c518;color:#000;border:none;border-radius:8px;font-size:1rem;font-weight:bold;cursor:pointer;transition:background .2s}
button.dl:hover{background:#e6b800}
button.dl:disabled{background:#555;color:#999;cursor:not-allowed}
.status{margin-top:16px;text-align:center;font-size:.9rem;color:#888;min-height:22px}
.status.err{color:#e74c3c}
.status.ok{color:#2ecc71}
.bar-wrap{height:4px;background:#222;border-radius:99px;margin-top:12px;overflow:hidden;display:none}
.bar{height:100%;width:40%;background:#f5c518;border-radius:99px;animation:slide 1.2s ease-in-out infinite}
@keyframes slide{0%{margin-left:-40%}100%{margin-left:110%}}
.platforms{margin-top:20px;text-align:center;font-size:.75rem;color:#444}
</style>
</head>
<body>
<h1>🎵 VibeDrop</h1>
<p class="sub">Paste any video URL → Convert to Audio</p>
<div class="box">
  <label>Video URL</label>
  <input type="url" id="url" placeholder="https://youtube.com/watch?v=..."/>
  <div class="fmt-label">Choose Audio Format</div>
  <div class="formats" id="formats"></div>
  <button class="dl" id="dlBtn" onclick="startDownload()">⬇ Download Audio</button>
  <div class="bar-wrap" id="barWrap"><div class="bar"></div></div>
  <div class="status" id="status"></div>
</div>
<div class="platforms">YouTube · Vimeo · TikTok · Instagram · Twitter · Facebook · SoundCloud · Dailymotion · Direct URLs</div>

<script>
const FORMATS = """ + str(AUDIO_FORMATS) + """;
let selected = 'mp3';

const grid = document.getElementById('formats');
FORMATS.forEach(f => {
  const b = document.createElement('button');
  b.className = 'fmt' + (f==='mp3'?' active':'');
  b.textContent = '.'+f;
  b.onclick = () => { document.querySelectorAll('.fmt').forEach(x=>x.classList.remove('active')); b.classList.add('active'); selected=f; };
  grid.appendChild(b);
});

async function startDownload() {
  const url = document.getElementById('url').value.trim();
  const st = document.getElementById('status');
  const btn = document.getElementById('dlBtn');
  const bar = document.getElementById('barWrap');
  if (!url) { st.className='status err'; st.textContent='Please paste a video URL!'; return; }
  btn.disabled=true; bar.style.display='block'; st.className='status'; st.textContent='Converting... please wait ⏳';
  try {
    const res = await fetch('/download', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url,format:selected})});
    if (!res.ok) { const e=await res.json(); throw new Error(e.error||'Failed'); }
    const blob = await res.blob();
    const cd = res.headers.get('Content-Disposition')||'';
    const nm = cd.match(/filename="?([^"]+)"?/);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = nm ? nm[1] : 'audio.'+selected;
    a.click();
    URL.revokeObjectURL(a.href);
    st.className='status ok'; st.textContent='Downloaded successfully!';
  } catch(e) { st.className='status err'; st.textContent='Error: '+e.message; }
  finally { btn.disabled=false; bar.style.display='none'; }
}
</script>
</body>
</html>"""


def detect_format(url):
    match = re.search(r'\.(' + '|'.join(VIDEO_FORMATS) + r')(\?|$|#)', url, re.IGNORECASE)
    return match.group(1).lower() if match else 'stream'


@app.route('/')
def index():
    return Response(HTML, mimetype='text/html')


@app.route('/download', methods=['POST'])
def download():
    url = request.json.get('url', '').strip()
    audio_fmt = request.json.get('format', 'mp3').lower()

    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    if audio_fmt not in AUDIO_FORMATS:
        return jsonify({'error': 'Unsupported format'}), 400

    codec = 'mp3' if audio_fmt in UNSUPPORTED_CODECS else audio_fmt

    try:
        tmp_dir = tempfile.mkdtemp()
        uid = str(uuid.uuid4())[:8]
        out_template = os.path.join(tmp_dir, f'{uid}.%(ext)s')

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': out_template,
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': codec, 'preferredquality': '320'}],
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = re.sub(r'[^\w\s-]', '', info.get('title', 'audio')).strip()[:60]

        files = os.listdir(tmp_dir)
        if not files:
            return jsonify({'error': 'Conversion failed'}), 500

        safe_file = os.path.basename(files[0])
        filepath = os.path.realpath(os.path.join(tmp_dir, safe_file))
        if not filepath.startswith(os.path.realpath(tmp_dir)):
            return jsonify({'error': 'Invalid path'}), 400

        return send_file(filepath, as_attachment=True, download_name=f'{title}.{codec}', mimetype='audio/mpeg')

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
