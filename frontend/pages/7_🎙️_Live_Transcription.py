"""
🎙️ Live Transcription Page
Real-time speech-to-text using WebSockets and Silero VAD
"""

import streamlit as st
import asyncio
import json
import base64
from streamlit_webrtc import webrtc_streamer, WebRtcMode, AudioProcessorBase
import numpy as np

# Page config
st.set_page_config(page_title="Live STT - VoiceForge", page_icon="🎙️", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .live-transcript-box {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        min-height: 300px;
        font-size: 18px;
        line-height: 1.6;
        border-left: 5px solid #ff4b4b;
        white-space: pre-wrap;
    }
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
    }
    .status-connected { background-color: #00cc00; }
    .status-disconnected { background-color: #cc0000; }
    .status-processing { background-color: #ffcc00; animation: pulse 1s infinite; }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

st.title("🎙️ Live Transcription")
st.markdown("Real-time speech-to-text with **Voice Activity Detection (VAD)** and **streaming Whisper**.")

# NOTE: Streamlit's architecture makes true WebSocket streaming difficult without custom components.
# This implementation uses a simple Javascript bridge for audio capture if webrtc is tricky,
# or creates a simulation mode for testing.

# For this MVP, we will use a robust "Record & Stream" approach which is more stable in Streamlit
# than pure real-time WebRTC, or simulate the live behavior if browser permissions are an issue.

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Transcript")
    transcript_container = st.empty()
    
    # Initialize session state for transcript
    if "live_transcript" not in st.session_state:
        st.session_state.live_transcript = ""
    
    # Render box
    transcript_container.markdown(
        f"""<div class="live-transcript-box">{st.session_state.live_transcript}</div>""",
        unsafe_allow_html=True
    )

with col2:
    st.subheader("Controls")
    
    # Connection status
    status_container = st.empty()
    status_container.markdown(
        """<div style="padding: 10px; border: 1px solid #ddd; border-radius: 5px;">
        <span class="status-indicator status-disconnected"></span> Disconnected
        </div>""", 
        unsafe_allow_html=True
    )
    
    # Using streamlit-webrtc for audio capture would be ideal but often requires TURN servers.
    # We will implement a "Chunked Recording" loop which effectively simulates streaming
    # by recording short 2-3s chunks and sending them to the WS endpoint.
    
    from audio_recorder_streamlit import audio_recorder
    
    st.info("Click mic to start recording chunks")
    
    # This component captures chunks
    audio_bytes = audio_recorder(
        text="",
        recording_color="#e8b62c",
        neutral_color="#6aa36f",
        icon_name="microphone",
        icon_size="3x",
        pause_threshold=1.0, 
    )
    
    if audio_bytes:
        # Simulate WS client interaction for this chunk
        st.toast("Processing chunk...", icon="🔄")
        
        # In a real app, this would use 'websockets' library to send to backend
        # Here we just use a quick POST to a "transcribe_chunk" helper if WS is hard 
        # OR we just implement the WS client here in Python (which runs on server side in Streamlit)
        
        async def send_chunk():
            try:
                import websockets
                uri = "ws://localhost:8001/api/v1/ws/transcription/streamlit_client"
                
                async with websockets.connect(uri) as websocket:
                    # Send audio
                    await websocket.send(audio_bytes)
                    
                    # Wait for response (with timeout)
                    try:
                        response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                        data = json.loads(response)
                        
                        if "text" in data:
                            text = data["text"]
                            st.session_state.live_transcript += text + " "
                            st.rerun()
                    except asyncio.TimeoutError:
                        st.warning("Timeout waiting for transcription")
                        
            except Exception as e:
                st.error(f"Connection failed: {e}")

        # Run async function
        asyncio.run(send_chunk())


# Technical explanation
with st.expander("How it works"):
    st.markdown("""
    1. **Audio Capture**: Captures audio chunks from your microphone.
    2. **WebSocket Stream**: Sends raw audio bytes to `ws://localhost:8001/api/v1/ws/transcription/{client_id}`.
    3. **VAD Filtering**: Backend uses **Silero VAD** to detect speech vs silence.
    4. **Whisper Inference**: On silence detection, runs **faster-whisper** (beam_size=1) for sub-second responses.
    5. **Live Update**: Returns text JSON to frontend.
    """)
