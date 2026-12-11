import streamlit as st
import yt_dlp
import os
import tempfile

st.set_page_config(page_title="VibeDrop", page_icon="🎵")

st.title("🎵 VibeDrop")
st.write("Paste any video link and download it as MP3")

url = st.text_input("Video URL", placeholder="https://youtube.com/watch?v=...")

if st.button("Convert & Download"):
    if not url.strip():
        st.error("Please paste a URL!")
    else:
        with st.spinner("Converting..."):
            try:
                tmp = tempfile.mkdtemp()
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': os.path.join(tmp, '%(title)s.%(ext)s'),
                    'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
                    'quiet': True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url.strip()])

                files = os.listdir(tmp)
                if files:
                    filepath = os.path.join(tmp, files[0])
                    with open(filepath, 'rb') as f:
                        st.success("Done! Click below to save")
                        st.download_button("⬇ Download MP3", f, file_name=files[0], mime="audio/mpeg")
            except Exception as e:
                st.error(f"Failed: {e}")
