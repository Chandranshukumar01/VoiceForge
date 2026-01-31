"""
🎭 Emotion Analysis
Detect emotions from audio (tone) and text (semantics)
"""

import streamlit as st
import requests
import json
import pandas as pd
import tempfile
import time
from io import BytesIO

# Page config
st.set_page_config(page_title="Emotion Analysis - VoiceForge", page_icon="🎭", layout="wide")

API_BASE = "http://localhost:8001/api/v1"

st.title("🎭 Emotion & Sentiment Analysis")
st.markdown("Analyze the **emotional tone** of speech (audio) and the **sentiment** of content (text).")

tab_audio, tab_text = st.tabs(["🔊 Audio Emotion", "📝 Text Sentiment"])

# --- AUDIO ANALYSIS ---
with tab_audio:
    st.header("Speech Emotion Recognition (SER)")
    st.info("Detects: Angry, Calm, Disgust, Fearful, Happy, Neutral, Sad, Surprised")
    
    uploaded_file = st.file_uploader("Upload Audio", type=["wav", "mp3", "m4a", "ogg"], key="audio_upload")
    
    if uploaded_file:
        st.audio(uploaded_file)
        
        if st.button("🎭 Analyze Emotion", type="primary"):
            with st.spinner("Analyzing audio tone... (this uses Wav2Vec2 and may take a moment)"):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)}
                    response = requests.post(
                        f"{API_BASE}/analysis/emotion/audio",
                        files=files,
                        timeout=120
                    )
                    response.raise_for_status()
                    result = response.json()
                    
                    # Display Results
                    c1, c2 = st.columns([1, 2])
                    
                    with c1:
                        st.markdown("### Dominant Emotion")
                        dominant = result["dominant_emotion"]
                        confidence = result["confidence"]
                        
                        # Emoji map
                        emojis = {
                            "angry": "😡", "calm": "😌", "disgust": "🤢", 
                            "fearful": "😨", "happy": "😄", "neutral": "😐", 
                            "sad": "😢", "surprised": "😲"
                        }
                        
                        st.header(f"{emojis.get(dominant, '❓')} {dominant.title()}")
                        st.metric("Confidence", f"{confidence:.1%}")
                    
                    with c2:
                        st.markdown("### Probability Distribution")
                        dist = result["distribution"]
                        df = pd.DataFrame([
                            {"Emotion": k.title(), "Score": v} 
                            for k, v in dist.items()
                        ]).sort_values("Score", ascending=False)
                        
                        st.bar_chart(df, x="Emotion", y="Score")
                        
                except Exception as e:
                    st.error(f"Analysis failed: {e}")

# --- TEXT ANALYSIS ---
with tab_text:
    st.header("Text Sentiment Analysis")
    st.markdown("Analyzes **Polarity** (Positive/Negative) and **Subjectivity** (Fact/Opinion).")
    
    txt_input = st.text_area("Enter text to analyze", height=150, placeholder="I am absolutely delighted with this new feature!")
    
    if st.button("📝 Analyze Sentiment"):
        if txt_input:
            try:
                response = requests.post(
                    f"{API_BASE}/analysis/sentiment/text",
                    data={"text": txt_input}
                )
                response.raise_for_status()
                res = response.json()
                
                c1, c2, c3 = st.columns(3)
                
                pol = res["polarity"]
                subj = res["subjectivity"]
                
                # Polarity logic
                if pol > 0.1:
                    pol_label = "Positive 😄"
                    pol_color = "normal"
                elif pol < -0.1:
                    pol_label = "Negative 😠"
                    pol_color = "inverse"
                else:
                    pol_label = "Neutral 😐"
                    pol_color = "off"
                    
                # Subjectivity logic
                if subj > 0.5:
                    subj_label = "Subjective (Opinion) 🗣️"
                else:
                    subj_label = "Objective (Fact) 📄"
                
                c1.metric("Result", pol_label)
                c2.metric("Polarity Score", f"{pol:.2f}", help="-1.0 (Neg) to 1.0 (Pos)")
                c3.metric("Subjectivity", f"{subj:.2f}", help="0.0 (Fact) to 1.0 (Opinion)")
                
                st.progress((pol + 1) / 2, text="Sentiment Meter")
                
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter some text first.")
