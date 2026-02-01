"""
Universal Communication Hub
The centerpiece of VoiceForge: Instant Speech-to-Speech and Signed Communication
"""

import streamlit as st
import requests
import time
import base64
from st_audiorecorder import st_audiorecorder

st.set_page_config(page_title="Universal Hub", page_icon="🚀", layout="wide")

# API Config
API_URL = st.session_state.get("api_base_url", "http://localhost:8001")
if "auth_token" not in st.session_state:
    st.session_state.auth_token = None

# Styles
st.markdown("""
<style>
.hub-card {
    background: linear-gradient(135deg, rgba(30,41,59,0.8), rgba(15,23,42,0.9));
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    transition: all 0.3s ease;
}
.hub-card:hover {
    border-color: #6366f1;
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(99, 102, 241, 0.15);
}
.big-icon {
    font-size: 3rem;
    margin-bottom: 15px;
}
.live-badge {
    background: #ef4444; 
    color: white; 
    padding: 2px 8px; 
    border-radius: 10px; 
    font-size: 0.7rem; 
    font-weight: bold;
    vertical-align: middle;
}
</style>
""", unsafe_allow_html=True)


def main():
    st.markdown("<h1 style='text-align: center; font-family: Orbitron;'>🚀 Universal Communication Hub</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #94a3b8;'>Bridging Speech, Text, and Sign Language in Real-Time</p>", unsafe_allow_html=True)
    
    # Mode Selection
    mode = st.radio("Select Mode", ["🗣️ Instant Speech-to-Speech", "🤟 Signed Communication", "📊 Meeting Intelligence"], 
                    horizontal=True, label_visibility="collapsed")
    
    st.divider()
    
    if mode == "🗣️ Instant Speech-to-Speech":
        render_s2s_interface()
    elif mode == "🤟 Signed Communication":
        render_sign_interface()
    elif mode == "📊 Meeting Intelligence":
        render_meeting_interface()


def render_s2s_interface():
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        <div class="hub-card">
            <div class="big-icon">🎙️ Input</div>
            <h3>Speak Now</h3>
            <p>Record your voice in any language.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Language Config
        c1, c2 = st.columns(2)
        with c1:
            src_lang = st.selectbox("I speak:", ["English (en)", "Hindi (hi)", "Spanish (es)", "French (fr)", "German (de)", "Japanese (ja)"])
        with c2:
            tgt_lang = st.selectbox("Translate to:", ["English (en)", "Hindi (hi)", "Spanish (es)", "French (fr)", "German (de)", "Japanese (ja)"], index=2)
            
        # Model Selection
        model_type = st.radio("Model Architecture", ["⚡ Fast (Local Bridge)", "🧠 SOTA (SeamlessM4T)"], horizontal=True, help="Select 'Fast' for local speed or 'SOTA' for max accuracy.")
        if model_type == "🧠 SOTA (SeamlessM4T)":
            st.warning("⚠️ SeamlessM4T model not detected locally. Falling back to Fast Bridge.")
            
        # Audio Recorder
        audio_bytes = st_audiorecorder("Click to Record", "Recording...", custom_style="font-size: 1.2rem;")
        
        if audio_bytes:
            st.audio(audio_bytes, format="audio/wav")
            if st.button("🚀 Translate & Speak", type="primary", use_container_width=True):
                process_s2s(audio_bytes, src_lang, tgt_lang)

    with col2:
        st.markdown("""
        <div class="hub-card">
            <div class="big-icon">🔊 Output</div>
            <h3>Translation</h3>
            <p>Hear the result instantly.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Results area
        if "s2s_result" in st.session_state:
            res = st.session_state.s2s_result
            
            st.success(f"**Recognized:** {res.get('source_text')}")
            st.info(f"**Translated:** {res.get('translated_text')}")
            
            # Auto-play audio (using HTML hack for auto-play if needed, or standard player)
            audio_b64 = res.get("audio_content")
            if audio_b64:
                st.audio(base64.b64decode(audio_b64), format="audio/mp3")
                
            with st.expander("⚡ Performance Metrics"):
                st.json(res.get("timings", {}))


def process_s2s(audio_bytes, src, tgt):
    try:
        with st.spinner("Processing Speech-to-Speech pipeline..."):
            # Extract codes
            src_code = src.split("(")[1].replace(")", "")
            tgt_code = tgt.split("(")[1].replace(")", "")
            
            files = {"file": ("input.wav", audio_bytes, "audio/wav")}
            data = {
                "source_lang": src_code,
                "target_lang": tgt_code,
                "voice_id": "en-US-AriaNeural" if tgt_code == "en" else None
            }
            
            headers = {}
            if st.session_state.auth_token:
                headers["Authorization"] = f"Bearer {st.session_state.auth_token}"
                
            resp = requests.post(f"{API_URL}/api/v1/s2s/process", files=files, data=data, headers=headers)
            
            if resp.status_code == 200:
                st.session_state.s2s_result = resp.json()
            else:
                st.error(f"Error: {resp.text}")
                
    except Exception as e:
        st.error(f"Connection failed: {e}")


def render_sign_interface():
    st.info("🚧 **Vision 2.0 Feature:** Detect Sign Language from Webcam & Speak it.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Text to Sign Avatar")
        txt = st.text_input("Enter text to sign:", "Hello World")
        if st.button("Animate Avatar"):
            st.image("https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjEx.../giphy.gif", caption="[Mock] ASL Animation")
            
    with col2:
        st.subheader("Sign to Speech (Beta)")
        st.markdown("*Use webcam to detect signs*")
        
        # Placeholder for webcam component
        st.image("https://via.placeholder.com/640x360?text=Webcam+Feed+(Hand+Tracking)", use_column_width=True)
        
        # Simulating button for "I signed 'Hello'"
        if st.button("🔮 Simulate 'HELLO' Sign Detection"):
            with st.spinner("Converting Sign -> Text -> Speech..."):
                # Call sign-bridge API
                process_sign_simulation("Hello friend")

def process_sign_simulation(text):
    try:
        payload = {"text": text, "voice_id": "en-US-AriaNeural"}
        headers = {}
        if st.session_state.auth_token:
             headers["Authorization"] = f"Bearer {st.session_state.auth_token}"
             
        resp = requests.post(f"{API_URL}/api/v1/sign-bridge/speak", json=payload, headers=headers)
        
        if resp.status_code == 200:
            data = resp.json()
            st.success(f"Detected: **{text}**")
            st.audio(base64.b64decode(data["audio_content"]), format="audio/mp3")
        else:
            st.error(resp.text)
    except Exception as e:
        st.error(str(e))

def render_meeting_interface():
    st.markdown("### 📊 Meeting Intelligence")
    st.markdown("Upload a recording to get: **Transcripts + Summary + Sentiment + Action Items**")
    
    uploaded_file = st.file_uploader("Upload Meeting Audio", type=["mp3", "wav", "m4a"])
    if uploaded_file and st.button("Analyze Meeting"):
        st.success("Analysis started... (Check 'Meeting Minutes' page for full details)")
        # In a real scenario, this would post to batch/meeting service
        
if __name__ == "__main__":
    main()
