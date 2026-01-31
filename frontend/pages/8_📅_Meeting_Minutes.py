"""
📅 Intelligent Meeting Minutes
Generate speakers, summary, and action items from meeting recordings
"""

import streamlit as st
import requests
import json
import pandas as pd
import time
from datetime import datetime

# Page config
st.set_page_config(page_title="Meeting Minutes - VoiceForge", page_icon="📅", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
    }
    .speaker-label {
        font-weight: bold;
        padding: 2px 6px;
        border-radius: 4px;
        margin-right: 8px;
    }
    .action-item {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 10px;
        margin-bottom: 8px;
        border-radius: 0 4px 4px 0;
    }
    .speaker-0 { background-color: #e3f2fd; color: #0d47a1; }
    .speaker-1 { background-color: #f3e5f5; color: #4a148c; }
    .speaker-2 { background-color: #e8f5e9; color: #1b5e20; }
    .speaker-3 { background-color: #fff3e0; color: #e65100; }
</style>
""", unsafe_allow_html=True)

# API base URL
API_BASE = "http://localhost:8001/api/v1"

def process_meeting(file, num_speakers):
    """Call meeting processing API (using transcripts endpoint heavily for now)."""
    # NOTE: Since we don't have a dedicated /meetings endpoint yet, we'll simulate
    # by uploading to standard transcription then adding our 'meeting' logic query param
    # For now, let's assume we create a new endpoint in transcripts.py
    
    try:
        files = {"file": (file.name, file.read(), file.type)}
        data = {
            "mode": "meeting", 
            "num_speakers": num_speakers if num_speakers > 0 else ""
        }
        
        # We need to add a specialized route for meetings, 
        # but for this MVP we can reuse the standard upload and standard post-processing?
        # Let's hit the transcript endpoint and assume we implement the 'meeting' mode there
        # OR create a dedicated meeting route. Let's create a dedicated route in next step.
        
        response = requests.post(
            f"{API_BASE}/transcripts/meeting",
            files=files,
            data=data,
            timeout=300 # 5 min timeout for meetings
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

st.title("📅 Intelligent Meeting Minutes")
st.markdown("Upload meeting audio to generate **Speaker Diarization**, **Summaries**, and **Action Items**.")

# File Uploader
uploaded_file = st.file_uploader("Upload Meeting Recording", type=["wav", "mp3", "m4a", "ogg"])

# Options
with st.expander("⚙️ Advanced Options"):
    num_speakers = st.number_input("Number of Speakers (Optional hint)", min_value=0, value=0, help="0 = Auto-detect")
    preprocess = st.checkbox("Enable Noise Reduction (Recommended)", value=True)

if uploaded_file:
    if st.button("🚀 Generate Minutes", type="primary", use_container_width=True):
        with st.spinner("Processing meeting... accurate diarization takes time (approx 10-20% of duration)..."):
            # Call API
            result = process_meeting(uploaded_file, num_speakers)
            
            if "error" in result:
                st.error(f"Processing failed: {result['error']}")
            else:
                st.success("Meeting processed successfully!")
                st.session_state.meeting_result = result
                st.rerun()

# Display Results
if "meeting_result" in st.session_state:
    data = st.session_state.meeting_result
    
    # 1. Dashboard Header
    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Duration", f"{data.get('metadata', {}).get('duration_seconds', 0):.0f}s")
    c2.metric("Speakers", len(data.get('speaker_stats', {})))
    c3.metric("Action Items", len(data.get('action_items', [])))
    c4.metric("Sentiment", data.get('sentiment', {}).get('overall', 'neutral').upper())
    
    # 2. Tabs
    tab_summary, tab_actions, tab_transcript, tab_analysis = st.tabs(["📝 Summary", "✅ Action Items", "💬 Transcript", "📊 Analysis"])
    
    with tab_summary:
        st.subheader("Executive Summary")
        st.info(data.get("summary", "No summary generated."))
        
        st.subheader("Key Topics")
        keywords = data.get("topics", [])
        if keywords:
            # Create chips
            st.markdown(" ".join([f"`{k['text']}`" for k in keywords[:10]]), unsafe_allow_html=True)
    
    with tab_actions:
        st.subheader("Action Items")
        actions = data.get("action_items", [])
        if actions:
            for item in actions:
                st.markdown(f"""<div class="action-item">☐ {item}</div>""", unsafe_allow_html=True)
        else:
            st.caption("No explicit action items detected.")
            
    with tab_transcript:
        st.subheader("Diarized Transcript")
        
        segments = data.get("transcript_segments", [])
        for seg in segments:
            # Color code speakers
            spk = seg.get("speaker", "UNKNOWN")
            spk_idx = 0
            if "SPEAKER_" in spk:
                try:
                    spk_idx = int(spk.split("_")[1]) % 4
                except:
                    pass
            
            st.markdown(
                f"""
                <div style="margin-bottom: 15px;">
                    <span class="speaker-label speaker-{spk_idx}">{spk}</span>
                    <span style="color: #666; font-size: 0.8em;">{seg['start']:.1f}s</span><br>
                    {seg['text']}
                </div>
                """,
                unsafe_allow_html=True
            )
            
    with tab_analysis:
        st.subheader("Speaker Participation")
        stats = data.get("speaker_stats", {})
        if stats:
            chart_data = pd.DataFrame([
                {"Speaker": k, "Duration (s)": v} for k,v in stats.items()
            ])
            st.bar_chart(chart_data, x="Speaker", y="Duration (s)")
            
        st.subheader("Sentiment Analysis")
        sent = data.get("sentiment", {})
        st.json(sent)
        
    # PDF Download (Stub)
    st.markdown("---")
    st.button("📄 Download PDF Report", disabled=True, help="Coming soon")

