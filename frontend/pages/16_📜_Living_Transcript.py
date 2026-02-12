"""
📜 Living Transcript
Interactive, collaborative intelligence document.
"""

import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(page_title="Living Transcript - VoiceForge", page_icon="📜", layout="wide")

st.title("📜 Living Transcript")
st.markdown("An **evolving document** that uses multi-modal cues and collective intelligence to improve in real-time.")

# --- CSS for Interactive Transcript ---
st.markdown("""
<style>
    .living-transcript {
        font-family: 'Inter', sans-serif;
        line-height: 1.6;
        padding: 20px;
        background: #f8f9fa;
        border-radius: 10px;
        border-left: 5px solid #6366f1;
    }
    .word {
        cursor: pointer;
        padding: 2px 4px;
        border-radius: 4px;
        transition: background 0.2s;
    }
    .word:hover {
        background: #e0e7ff;
        text-decoration: underline;
    }
    .uncertain {
        border-bottom: 2px dashed #f59e0b;
    }
    .recovered {
        color: #059669;
        font-weight: 500;
    }
    .speaker-row {
        margin-top: 15px;
        font-weight: bold;
        color: #4b5563;
    }
    .emotion-tag {
        font-size: 0.8rem;
        padding: 2px 8px;
        background: #ede9fe;
        color: #7c3aed;
        border-radius: 999px;
        margin-left: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- Mock Data for Interactive UI ---
meeting_data = {
    "segments": [
        {
            "speaker": "Sarah",
            "emotion": "Happy",
            "words": [
                {"text": "The", "confidence": 0.99},
                {"text": "marketing", "confidence": 0.98},
                {"text": "budget", "confidence": 0.99},
                {"text": "is", "confidence": 0.99},
                {"text": "set", "confidence": 0.97},
                {"text": "at", "confidence": 0.99},
                {"text": "one", "confidence": 0.45, "uncertain": True, "alternatives": ["one", "two", "three"]},
                {"text": "point", "confidence": 0.99},
                {"text": "five", "confidence": 0.42, "uncertain": True, "alternatives": ["five", "nine"], "visual_match": "five"},
                {"text": "million.", "confidence": 0.99}
            ]
        }
    ]
}

# --- Render Interactive HTML ---
html_content = '<div class="living-transcript">'
for seg in meeting_data["segments"]:
    html_content += f'<div class="speaker-row">{seg["speaker"]} <span class="emotion-tag">🎭 {seg["emotion"]}</span></div>'
    html_content += '<div class="text-row">'
    for word in seg["words"]:
        cls = "word"
        if word.get("uncertain"): cls += " uncertain"
        if word.get("visual_match"): cls += " recovered"

        alt_str = json.dumps(word.get("alternatives", []))
        html_content += f'<span class="{cls}" title="Confidence: {word["confidence"]:.0%}" onclick="alert(\'Alternatives: {alt_str}\')">{word["text"]} </span>'
    html_content += '</div>'
html_content += '</div>'

components.html(html_content, height=300, scrolling=True)

# --- Collective Intelligence Dashboard ---
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.subheader("🐝 Collective Hive Mind")
    st.info("**Federated Learning Status**: Privacy Preserved ✅")
    st.metric("Global Accuracy Gain", "+4.2%", "This Week")
    if st.button("🚀 Submit Local Corrections"):
        st.success("Encrypted update sent to collective intelligence server.")

with col2:
    st.subheader("👁️ Multi-Modal Recovery")
    st.markdown("""
    - **Visual Sync**: Lip movements confirmed 2 words.
    - **Context Match**: 'marketing budget' context favored prediction.
    - **Personalized**: Adapted to speaker's emphasis patterns.
    """)
    st.progress(0.92, text="Multimodal Confidence")

# Proactive Suggestions
st.markdown("---")
st.subheader("💡 Proactive Intelligence")
st.write("Based on the current document, you might want to:")
c1, c2, c3 = st.columns(3)
if c1.button("📋 Extract Action Items"):
    st.write("Extraction complete.")
if c2.button("📅 Schedule Budget Review"):
    st.write("Calendar event drafted.")
if c3.button("✉️ Email Summary to Sarah"):
    st.write("Draft ready.")
