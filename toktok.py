import sys
import subprocess
import threading
import os
import streamlit.components.v1 as components

# Install streamlit jika belum ada
try:
    import streamlit as st
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
    import streamlit as st


def run_ffmpeg(video_path, stream_key, log_callback):
    """Streaming video loop ke TikTok Live"""

    output_url = f"rtmp://live.tiktok.com/live/{stream_key}"

    cmd = [
        "ffmpeg",
        "-stream_loop", "-1",          # Loop video tanpa henti
        "-re",
        "-i", video_path,
        "-vf", "scale=720:1280,fps=30",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-profile:v", "baseline",
        "-level", "3.1",
        "-pix_fmt", "yuv420p",
        "-b:v", "2000k",
        "-maxrate", "2000k",
        "-bufsize", "4000k",
        "-g", "60",
        "-keyint_min", "60",
        "-c:a", "aac",
        "-b:a", "128k",
        "-ar", "44100",
        "-ac", "2",
        "-f", "flv",
        output_url
    ]

    log_callback(f"Menjalankan: {' '.join(cmd)}")

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        for line in process.stdout:
            log_callback(line.strip())
        process.wait()
    except Exception as e:
        log_callback(f"Error: {e}")
    finally:
        log_callback("Streaming berhenti.")


def main():
    st.set_page_config(page_title="TikTok Live Streaming", page_icon="📱", layout="wide")
    st.title("📱 Live Streaming ke TikTok")

    st.config.set_option("server.maxUploadSize", 1000)

    # List video
    video_files = [f for f in os.listdir('.') if f.endswith(('.mp4', '.flv'))]

    st.write("🎞️ Pilih video untuk live TikTok:")
    selected_video = st.selectbox("Video lokal", video_files) if video_files else None

    uploaded_file = st.file_uploader(
        "Atau upload video (MP4 / FLV – H264 + AAC)",
        type=['mp4', 'flv']
    )

    if uploaded_file:
        with open(uploaded_file.name, "wb") as f:
            f.write(uploaded_file.read())
        st.success("✅ Video berhasil diupload!")
        video_path = uploaded_file.name
    elif selected_video:
        video_path = selected_video
    else:
        video_path = None

    stream_key = st.text_input("🔑 TikTok Stream Key", type="password")

    log_placeholder = st.empty()
    logs = []

    def log_callback(msg):
        logs.append(msg)
        log_placeholder.text("\n".join(logs[-20:]))

    if 'ffmpeg_thread' not in st.session_state:
        st.session_state['ffmpeg_thread'] = None

    if st.button("🚀 Mulai Live TikTok"):
        if not video_path or not stream_key:
            st.error("❌ Video dan Stream Key wajib diisi!")
        else:
            st.session_state['ffmpeg_thread'] = threading.Thread(
                target=run_ffmpeg,
                args=(video_path, stream_key, log_callback),
                daemon=True
            )
            st.session_state['ffmpeg_thread'].start()
            st.success("✅ Live TikTok dimulai!")

    if st.button("🛑 Stop Live"):
        os.system("pkill ffmpeg")
        st.warning("⚠️ Live TikTok dihentikan!")

    log_placeholder.text("\n".join(logs[-20:]))


if __name__ == "__main__":
    main()
