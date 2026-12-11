import streamlit as st
import yt_dlp
import os
import tempfile

st.set_page_config(page_title="VibeDrop", page_icon="🎵")

st.title("🎵 VibeDrop")
st.write("Paste any video link to download its audio")

url = st.text_input("🔗 Video URL", placeholder="https://youtube.com/watch?v=...")

if st.button("Convert & Download", use_container_width=True):
    if not url.strip():
        st.error("Please paste a video URL!")
    else:
        with st.spinner("Fetching audio... please wait"):
            try:
                tmp = tempfile.mkdtemp()
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': os.path.join(tmp, '%(title)s.%(ext)s'),
                    'quiet': True,
                    'no_warnings': True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url.strip(), download=True)
                    title = info.get('title', 'audio')

                files = os.listdir(tmp)
                if files:
                    filepath = os.path.join(tmp, files[0])
                    ext = files[0].split('.')[-1]
                    with open(filepath, 'rb') as f:
                        st.success(f"✅ Done!")
                        st.download_button(
                            label=f"⬇ Download {title[:40]}",
                            data=f,
                            file_name=files[0],
                            mime="audio/mpeg",
                            use_container_width=True
                        )
            except Exception as e:
                st.error(f"Failed: {e}")

st.markdown("---")
st.caption("Supports: YouTube · TikTok · Instagram · Twitter · Vimeo · Facebook · SoundCloud · 100+ more")
