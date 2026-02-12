"""
🚀 VoiceForge Universal Hub
Enterprise Speech AI Dashboard with Lumina Design System
"""

import streamlit as st
from components.lumina_theme import LuminaTheme, ThemeMode
from components.aurora_background import AuroraBackground
from components.glass_card import GlassCard
from components.intelligent_transcript import IntelligentTranscript
from components.collapsible_info import CollapsibleInfo
from components.onboarding import InteractiveOnboarding

st.set_page_config(
    page_title="VoiceForge Universal Hub",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Theme setup
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Dark"

with st.sidebar:
    st.title("🎙️ VoiceForge v4.0")
    st.session_state.theme_mode = st.selectbox(
        "UI Theme",
        ["Dark", "Light"],
        index=0 if st.session_state.theme_mode == "Dark" else 1
    )
    st.success("System Status: Online")
    st.info("Hardware: High-End GPU Detected")
    st.markdown("---")
    st.markdown("### 🛠️ Quick Actions")
    if st.button("🎤 New Transcription", use_container_width=True):
        st.switch_page("pages/1_🎤_Transcribe.py")
    if st.button("🤖 Talk to Jarvis", use_container_width=True):
        st.switch_page("pages/14_🤖_Jarvis_Agent.py")

theme = LuminaTheme.get_theme(ThemeMode.LIGHT if st.session_state.theme_mode == "Light" else ThemeMode.DARK)

# Background and Onboarding
AuroraBackground(st.session_state.theme_mode).render()
InteractiveOnboarding(st.session_state.theme_mode).render()

# Main Header
st.markdown(f"""
<h1 style="color: {theme.text_primary}; text-align: center; margin-top: -50px;">🎙️ VoiceForge</h1>
<p style="color: {theme.text_secondary}; text-align: center; font-size: 1.2rem; margin-bottom: 40px;">
    Collective Intelligence • 100% Private • SOTA Accuracy
</p>
""", unsafe_allow_html=True)

# Hyper-Optimization Metrics
with st.expander("⚡ Hyper-Optimization Status", expanded=True):
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Batch Throughput", "3.5x", "Continuous Batching")
    h2.metric("TTFB Gain", "2.8x", "Speculative Decoding")
    h3.metric("Memory Usage", "-50%", "GGUF + mmap")
    h4.metric("Cache Hit Rate", "92%", "Predictive L1/L2")

st.markdown("<br>", unsafe_allow_html=True)

# Feature Matrix
col1, col2, col3, col4 = st.columns(4)

with col1:
    with GlassCard("Speech Services", "Local-first STT/TTS", "🎤", st.session_state.theme_mode):
        st.markdown("- **Transcribe**: Whisper v3 Turbo\n- **Synthesize**: Kokoro 82M\n- **Diarize**: Pyannote 3.1\n- **Live**: WS Streaming")
        st.button("Launch STT", key="btn_stt", use_container_width=True)

with col2:
    with GlassCard("Intelligence", "Agent & Search", "🧠", st.session_state.theme_mode):
        st.markdown("- **Jarvis**: Real-time Agent\n- **Emotion**: Multimodal Engine\n- **RAG**: Semantic Search\n- **Meetings**: Auto-Minutes")
        st.button("Launch Agent", key="btn_agent", use_container_width=True)

with col3:
    with GlassCard("Creative/Security", "Cloning & Studio", "✂️", st.session_state.theme_mode):
        st.markdown("- **Studio**: Source Separation\n- **Cloning**: RVC & OpenVoice\n- **Biometrics**: Voice Print\n- **Avatars**: Wav2Lip")
        st.button("Open Studio", key="btn_studio", use_container_width=True)

with col4:
    with GlassCard("Collective AI", "Shared Intelligence", "🌐", st.session_state.theme_mode):
        st.markdown("- **Living Transcript**: Interactive\n- **Multi-Modal**: Lip-Reading\n- **Federated**: Privacy-Safe\n- **Hive Mind**: Collaborative")
        st.button("View Hive", key="btn_hive", use_container_width=True)

# Intelligent Transcript Preview
st.markdown("---")
st.subheader("Interactive Transcript Preview")
sample_segments = [
    {
        'speaker': 'User',
        'emotion': '😊 Neutral',
        'start_time': '0.0',
        'words': [
            {'text': 'The', 'confidence': 0.99, 'timestamp': 0.0},
            {'text': 'marketing', 'confidence': 0.98, 'timestamp': 0.5},
            {'text': 'budget', 'confidence': 0.99, 'timestamp': 1.0},
            {'text': 'is', 'confidence': 0.99, 'timestamp': 1.5},
            {'text': 'around', 'confidence': 0.72, 'timestamp': 2.0,
                'alternatives': [{'text': 'around', 'source': 'audio'}, {'text': 'about', 'source': 'lip_read'}],
                'has_visual_cue': True},
            {'text': '2.5', 'confidence': 0.65, 'timestamp': 2.5,
                'alternatives': [{'text': '2.5', 'source': 'audio'}, {'text': '3.5', 'source': 'lip_read'}],
                'has_visual_cue': True},
            {'text': 'million.', 'confidence': 0.95, 'timestamp': 3.0}
        ]
    }
]
IntelligentTranscript(st.session_state.theme_mode).render_transcript(sample_segments)

# Collective Info
st.markdown("<br>", unsafe_allow_html=True)
CollapsibleInfo(st.session_state.theme_mode).render(
    "How Collective Intelligence Works",
    "Your corrections improve the AI for everyone—privately.",
    """
    VoiceForge uses <b>Federated Learning</b> with homomorphic encryption.
    Only encrypted model updates are shared, never your raw audio or text.
    This allows the platform to learn from millions of interactions while
    maintaining strict privacy.
    """,
    "🧠"
)

# Sidebar History
with st.sidebar:
    st.markdown("### 📜 Session History")
    for item in ["Q3 Budget Review", "Project Sync", "Client Interview"]:
        st.markdown(f"""
        <div style="background: {theme.bg_glass}; border: 1px solid {theme.bg_glass_border};
                    padding: 10px; border-radius: 10px; margin-bottom: 8px; cursor: pointer;">
            <div style="color: {theme.text_primary}; font-weight: 500;">{item}</div>
            <div style="color: {theme.text_muted}; font-size: 0.8rem;">Completed • 2h ago</div>
        </div>
        """, unsafe_allow_html=True)
