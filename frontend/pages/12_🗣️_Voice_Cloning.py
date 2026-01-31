"""
🗣️ Voice Cloning (XTTS)
Clone voices using Coqui XTTS v2.
"""

import streamlit as st
import requests

# Page config
st.set_page_config(page_title="Voice Cloning - VoiceForge", page_icon="🗣️", layout="wide")

API_BASE = "http://localhost:8001/api/v1"

st.title("🗣️ Voice Cloning Studio")
st.markdown("""
**Clone any voice** using just a few seconds of reference audio. 
Powered by **Coqui XTTS v2** (State-of-the-Art Open Source Model).
""")

# Warning about heavy model
st.warning("⚠️ **Heavy Operation**: First run requires downloading the XTTS model (~2GB). Cloning takes 5-20 seconds on GPU.")

col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. Upload Reference Voice")
    ref_files = st.file_uploader(
        "Upload reference audio (WAV/MP3)", 
        type=["wav", "mp3"], 
        accept_multiple_files=True,
        help="Upload 1-3 samples. Short samples (3-10s) are best. Ensure high quality."
    )
    
    if ref_files:
        st.audio(ref_files[0])
        st.caption(f"Selected {len(ref_files)} reference files.")

with col2:
    st.header("2. Input Text")
    text = st.text_area("Text to Speak", "Hello! This is a test of my cloned voice. I can speak in multiple languages.", height=150)
    
    language = st.selectbox("Language", ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko"])
    
    if st.button("🗣️ Generate Cloned Speech", type="primary", disabled=not ref_files):
        with st.spinner("Synthesizing... (May take a while)"):
            try:
                # Prepare upload
                files_list = [("files", (f.name, f.getvalue(), f.type)) for f in ref_files]
                data = {
                    "text": text,
                    "language": language
                }
                
                response = requests.post(f"{API_BASE}/clone/synthesize", files=files_list, data=data)
                
                if response.status_code == 200:
                    st.success("Analysis Complete!")
                    st.audio(response.content)
                    
                    st.download_button(
                        "⬇️ Download Clone",
                        data=response.content,
                        file_name="cloned_voice.wav",
                        mime="audio/wav"
                    )
                else:
                    st.error(f"Error: {response.text}")
                    if response.status_code == 503:
                        st.info("💡 Hint: Is the 'TTS' library installed? Check backend logs.")
                        
            except Exception as e:
                st.error(f"Request failed: {e}")

st.markdown("---")
st.markdown("### tips for best results")
st.markdown("""
*   **Clean Audio**: Use reference audio with NO background noise or music.
*   **Duration**: 3 to 10 seconds is optimal. Longer files don't necessarily improve quality.
*   **Language**: XTTS supports cross-language cloning (e.g., clone a German speaker speaking English).
""")
