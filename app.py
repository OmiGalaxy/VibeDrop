import streamlit as st
import yt_dlp
import os
import tempfile

AUDIO_FORMATS = ['mp3','wav','aac','flac','ogg','m4a','opus','wma','aiff','ac3','dts','ape']

st.set_page_config(page_title="VibeDrop", page_icon="🎵")

st.title("🎵 VibeDrop")
st.write("Paste any video link — YouTube, TikTok, Instagram, Vimeo and more")

url = st.text_input("🔗 Video URL", placeholder="https://youtube.com/watch?v=...")
fmt = st.selectbox("🎧 Output Format", AUDIO_FORMATS)

if st.button("Convert & Download", use_container_width=True):
    if not url.strip():
        st.error("Please paste a video URL!")
    else:
        with st.spinner(f"Converting to {fmt.upper()}... please wait"):
            try:
                tmp = tempfile.mkdtemp()
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': os.path.join(tmp, '%(title)s.%(ext)s'),
                    'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': fmt, 'preferredquality': '192'}],
                    'quiet': True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url.strip()])

                files = os.listdir(tmp)
                if files:
                    filepath = os.path.join(tmp, files[0])
                    with open(filepath, 'rb') as f:
                        st.success("Done! Click below to save")
                        st.download_button(f"⬇ Download .{fmt.upper()}", f, file_name=files[0], mime="audio/mpeg", use_container_width=True)
            except Exception as e:
                st.error(f"Failed: {e}")

st.markdown("---")
st.caption("Supports: YouTube · TikTok · Instagram · Twitter · Vimeo · Facebook · SoundCloud · and 100+ more")
