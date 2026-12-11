import streamlit as st
import yt_dlp
import os
import re
import tempfile
import uuid

AUDIO_FORMATS = [
    'mp3','wav','aac','flac','wma','ogg','m4a','aiff',
    'alac','amr','opus','au','ac3','dts','ape'
]

UNSUPPORTED_CODECS = {'aif','alac','caf','wv','tta'}

st.set_page_config(page_title="VibeDrop", page_icon="🎵", layout="centered")

st.markdown("""
<style>
body { background: #0d0d0d; }
.stApp { background: #0d0d0d; }
h1 { color: #f5c518 !important; text-align: center; }
.sub { text-align:center; color:#888; margin-bottom:20px; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>🎵 VibeDrop</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub'>Paste any video URL and convert to audio</p>", unsafe_allow_html=True)

url = st.text_input("🔗 Video URL", placeholder="https://youtube.com/watch?v=...")
fmt = st.selectbox("🎧 Audio Format", AUDIO_FORMATS)

if st.button("⬇ Download Audio", use_container_width=True):
    if not url.strip():
        st.error("Please paste a video URL!")
    else:
        with st.spinner("Converting... please wait ⏳"):
            try:
                codec = 'mp3' if fmt in UNSUPPORTED_CODECS else fmt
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
                    info = ydl.extract_info(url.strip(), download=True)
                    title = re.sub(r'[^\w\s-]', '', info.get('title', 'audio')).strip()[:60]

                files = os.listdir(tmp_dir)
                if not files:
                    st.error("Conversion failed — no output file found")
                else:
                    filepath = os.path.join(tmp_dir, files[0])
                    with open(filepath, 'rb') as f:
                        st.success(f"✅ Ready! Click below to download")
                        st.download_button(
                            label=f"⬇ Save {title}.{codec}",
                            data=f,
                            file_name=f"{title}.{codec}",
                            mime="audio/mpeg",
                            use_container_width=True
                        )
            except Exception as e:
                st.error(f"Error: {str(e)}")

st.markdown("---")
st.markdown("<p style='text-align:center;color:#444;font-size:.8rem'>YouTube · Vimeo · TikTok · Instagram · Twitter · SoundCloud · and 100+ more</p>", unsafe_allow_html=True)
