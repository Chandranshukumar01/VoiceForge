"""
🤟 Sign Language Recognition
Real-time ASL alphabet recognition using webcam and MediaPipe.
"""

import streamlit as st
import requests
import base64
import json
from PIL import Image
import io

# Page config
st.set_page_config(
    page_title="Sign Language | VoiceForge",
    page_icon="🤟",
    layout="wide"
)

# API Configuration
API_BASE = "http://localhost:8000/api/v1"

st.title("🤟 Sign Language Recognition")
st.markdown("""
Recognize American Sign Language (ASL) alphabet using your webcam or uploaded images.

> **Note**: This feature uses MediaPipe for hand tracking and a rule-based classifier 
> for ASL static signs. Letters J and Z (which require motion) are not yet supported.
""")

# Tabs for different input methods
tab1, tab2, tab3 = st.tabs(["📷 Upload Image", "🎥 Live Webcam", "🤖 Sign Avatar"])

with tab1:
    st.subheader("Upload an Image of a Hand Sign")
    
    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "webp"],
        help="Upload a clear image of your hand making an ASL letter sign"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
    
    with col2:
        if uploaded_file:
            if st.button("🔍 Recognize Sign", type="primary"):
                with st.spinner("Analyzing hand position..."):
                    # Reset file pointer
                    uploaded_file.seek(0)
                    
                    try:
                        response = requests.post(
                            f"{API_BASE}/sign/recognize",
                            files={"file": ("image.jpg", uploaded_file.read(), "image/jpeg")}
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            
                            if result.get("predictions"):
                                st.success("✅ Hand detected!")
                                
                                for pred in result["predictions"]:
                                    letter = pred["letter"]
                                    confidence = pred["confidence"]
                                    
                                    st.metric(
                                        label="Predicted Letter",
                                        value=letter,
                                        delta=f"{confidence:.0%} confidence"
                                    )
                            else:
                                st.warning("No hands detected in the image. Please try another image.")
                        else:
                            st.error(f"API Error: {response.text}")
                            
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to backend. Is the server running?")

with tab2:
    st.subheader("Live Webcam Recognition")
    
    st.info("""
    **Coming Soon!** Live webcam recognition requires a WebSocket connection.
    
    For now, you can:
    1. Take a photo of your hand sign
    2. Upload it using the "Upload Image" tab
    
    **Supported Letters**: A, B, C, D, I, L, U, V, W, Y, 5 (open hand)
    """)
    
    # Show ASL reference chart
    st.subheader("📚 ASL Alphabet Reference")
    
    st.markdown("""
    | Letter | Hand Position |
    |--------|--------------|
    | A | Fist with thumb to side |
    | B | All fingers up, thumb tucked |
    | D | Index up, others down |
    | I | Pinky only extended |
    | L | Index and thumb extended (L shape) |
    | V | Index and middle extended (peace sign) |
    | W | Index, middle, ring extended |
    | Y | Thumb and pinky extended |
    | 5 | All five fingers spread |
    """)

with tab3:
    st.subheader("Text to Sign Language Avatar")
    
    text_input = st.text_input("Enter text to translate (e.g. 'HELLO'):", "HELLO")
    
    if st.button("Generate Animation", type="primary"):
        if not text_input.strip():
            st.warning("Please enter some text.")
        else:
            try:
                with st.spinner("Generating sign sequence..."):
                    response = requests.post(
                        f"{API_BASE}/sign/animate",
                        json={"text": text_input}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        sequence = data.get("sequence", [])
                        
                        st.success(f"Generated {len(sequence)} frames.")
                        
                        # Display as a carousel or timed sequence
                        # Streamlit doesn't support easy animation, so we'll use a placeholder loop
                        
                        frame_placeholder = st.empty()
                        caption_placeholder = st.empty()
                        
                        import time
                        
                        # Loop through frames
                        for idx, frame in enumerate(sequence):
                            if frame["type"] == "letter":
                                try:
                                    # Need to verify if URL is valid or fallback to local
                                    # For demo validation, we will display the image
                                    frame_placeholder.image(
                                        frame["image_url"], 
                                        width=300,
                                        caption=f"Sign for '{frame['value']}'"
                                    )
                                    caption_placeholder.markdown(f"**Current Letter: {frame['value']}**")
                                except:
                                    frame_placeholder.error(f"Could not load image for {frame['value']}")
                                
                                time.sleep(1.0) # 1 sec per letter
                                
                            elif frame["type"] == "space":
                                frame_placeholder.empty()
                                caption_placeholder.info("(Space)")
                                time.sleep(0.5)
                        
                        st.info("Animation Complete.")
                        
                    else:
                        st.error(f"API Error: {response.text}")
            
            except Exception as e:
                st.error(f"Connection error: {e}")

# Sidebar info
with st.sidebar:
    st.header("About")
    st.markdown("""
    This feature uses:
    - **MediaPipe Hands** for landmark detection
    - **Rule-based classifier** for ASL recognition
    
    **Accuracy**: ~70-85% for static signs
    
    **Future Plans**:
    - Neural network classifier for improved accuracy
    - Motion signs (J, Z) support
    - Full word/phrase recognition
    """)
    
    # Check API health
    try:
        health = requests.get(f"{API_BASE}/sign/health", timeout=2)
        if health.status_code == 200:
            st.success("✅ Sign Service Online")
        else:
            st.warning("⚠️ Service unavailable")
    except:
        st.error("❌ Backend offline")
