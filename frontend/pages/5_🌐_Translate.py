"""
🌐 Translate Page
Audio and Text Translation with 20+ Language Pairs
"""

import streamlit as st
import requests
import base64
import tempfile
from io import BytesIO

# Page config
st.set_page_config(page_title="Translate - VoiceForge", page_icon="🌐", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .language-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        color: white;
        text-align: center;
        margin: 10px 0;
    }
    .translation-box {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #667eea;
        min-height: 150px;
    }
    .stTextArea textarea {
        font-size: 16px !important;
    }
    .flag-emoji {
        font-size: 48px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# API base URL
API_BASE = "http://localhost:8001/api/v1"

# Language options
LANGUAGES = {
    "en": {"name": "English", "flag": "🇺🇸"},
    "hi": {"name": "Hindi", "flag": "🇮🇳"},
    "es": {"name": "Spanish", "flag": "🇪🇸"},
    "fr": {"name": "French", "flag": "🇫🇷"},
    "de": {"name": "German", "flag": "🇩🇪"},
    "zh": {"name": "Chinese", "flag": "🇨🇳"},
    "ja": {"name": "Japanese", "flag": "🇯🇵"},
    "ko": {"name": "Korean", "flag": "🇰🇷"},
    "ar": {"name": "Arabic", "flag": "🇸🇦"},
    "ru": {"name": "Russian", "flag": "🇷🇺"},
    "pt": {"name": "Portuguese", "flag": "🇧🇷"},
}

def get_language_display(code):
    """Get display name with flag for a language code."""
    lang = LANGUAGES.get(code, {"name": code, "flag": "🌐"})
    return f"{lang['flag']} {lang['name']}"


def translate_text(text: str, source_lang: str, target_lang: str) -> dict:
    """Call translation API."""
    try:
        response = requests.post(
            f"{API_BASE}/translation/text",
            json={
                "text": text,
                "source_lang": source_lang,
                "target_lang": target_lang,
                "use_pivot": True,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def translate_audio(audio_bytes: bytes, source_lang: str, target_lang: str, generate_audio: bool) -> dict:
    """Call audio translation API."""
    try:
        files = {"file": ("audio.wav", audio_bytes, "audio/wav")}
        data = {
            "source_lang": source_lang,
            "target_lang": target_lang,
            "generate_audio": str(generate_audio).lower(),
        }
        response = requests.post(
            f"{API_BASE}/translation/audio",
            files=files,
            data=data,
            timeout=120,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def detect_language(text: str) -> dict:
    """Call language detection API."""
    try:
        response = requests.post(
            f"{API_BASE}/translation/detect",
            data={"text": text},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


# Main UI
st.title("🌐 Universal Translator")
st.markdown("Translate text and audio between **20+ languages** using AI")

# Tabs for different translation modes
tab1, tab2 = st.tabs(["📝 Text Translation", "🎤 Audio Translation"])

# ==================== TEXT TRANSLATION ====================
with tab1:
    st.subheader("Text Translation")
    
    # Language selection
    col1, col_arrow, col2 = st.columns([2, 1, 2])
    
    with col1:
        source_lang = st.selectbox(
            "From",
            options=list(LANGUAGES.keys()),
            format_func=get_language_display,
            index=1,  # Hindi default
            key="text_source",
        )
    
    with col_arrow:
        st.markdown("<div style='text-align: center; padding-top: 25px; font-size: 24px;'>➡️</div>", unsafe_allow_html=True)
    
    with col2:
        target_lang = st.selectbox(
            "To",
            options=list(LANGUAGES.keys()),
            format_func=get_language_display,
            index=0,  # English default
            key="text_target",
        )
    
    # Text input/output
    col_input, col_output = st.columns(2)
    
    with col_input:
        st.markdown(f"**{get_language_display(source_lang)}**")
        source_text = st.text_area(
            "Enter text to translate",
            height=200,
            placeholder="Type or paste your text here...",
            key="source_text",
            label_visibility="collapsed",
        )
        
        # Character count
        char_count = len(source_text)
        st.caption(f"{char_count}/5000 characters")
        
        # Detect language button
        if st.button("🔍 Detect Language", key="detect_btn"):
            if source_text.strip() and len(source_text) >= 10:
                with st.spinner("Detecting..."):
                    result = detect_language(source_text)
                    if "error" not in result:
                        detected = result.get("detected_language", "unknown")
                        confidence = result.get("confidence", 0)
                        st.info(f"Detected: **{get_language_display(detected)}** ({confidence*100:.1f}% confidence)")
                    else:
                        st.error(f"Detection failed: {result['error']}")
            else:
                st.warning("Enter at least 10 characters for detection")
    
    with col_output:
        st.markdown(f"**{get_language_display(target_lang)}**")
        
        # Translation result container
        if "translated_text" not in st.session_state:
            st.session_state.translated_text = ""
        
        translated_container = st.container()
        with translated_container:
            st.markdown(
                f"""<div class="translation-box">{st.session_state.translated_text or '<span style="color: #999;">Translation will appear here...</span>'}</div>""",
                unsafe_allow_html=True,
            )
    
    # Translate button
    translate_btn = st.button("🌐 Translate", type="primary", use_container_width=True)
    
    if translate_btn:
        if not source_text.strip():
            st.error("Please enter some text to translate")
        elif source_lang == target_lang:
            st.session_state.translated_text = source_text
            st.rerun()
        else:
            with st.spinner(f"Translating from {LANGUAGES[source_lang]['name']} to {LANGUAGES[target_lang]['name']}..."):
                result = translate_text(source_text, source_lang, target_lang)
                
                if "error" in result:
                    st.error(f"Translation failed: {result['error']}")
                else:
                    st.session_state.translated_text = result.get("translated_text", "")
                    
                    # Show metadata
                    col_time, col_words, col_model = st.columns(3)
                    with col_time:
                        st.metric("Processing Time", f"{result.get('processing_time', 0):.2f}s")
                    with col_words:
                        st.metric("Word Count", result.get("word_count", 0))
                    with col_model:
                        pivot = "Yes" if result.get("pivot_used") else "No"
                        st.metric("Pivot Used", pivot)
                    
                    st.rerun()

# ==================== AUDIO TRANSLATION ====================
with tab2:
    st.subheader("Audio Translation")
    st.markdown("Upload an audio file or record directly — we'll transcribe, translate, and synthesize!")
    
    # Language selection
    col1, col_arrow, col2 = st.columns([2, 1, 2])
    
    with col1:
        audio_source_lang = st.selectbox(
            "Source Language",
            options=list(LANGUAGES.keys()),
            format_func=get_language_display,
            index=1,  # Hindi
            key="audio_source",
        )
    
    with col_arrow:
        st.markdown("<div style='text-align: center; padding-top: 25px; font-size: 24px;'>➡️</div>", unsafe_allow_html=True)
    
    with col2:
        audio_target_lang = st.selectbox(
            "Target Language",
            options=list(LANGUAGES.keys()),
            format_func=get_language_display,
            index=0,  # English
            key="audio_target",
        )
    
    # Audio input
    st.markdown("---")
    audio_file = st.file_uploader(
        "Upload Audio File",
        type=["wav", "mp3", "m4a", "ogg", "flac"],
        help="Supported formats: WAV, MP3, M4A, OGG, FLAC",
    )
    
    # Option to generate TTS
    generate_tts = st.checkbox("🔊 Generate audio output in target language", value=True)
    
    # Translate button
    if st.button("🌐 Translate Audio", type="primary", use_container_width=True):
        if not audio_file:
            st.error("Please upload an audio file")
        else:
            with st.spinner("Processing audio translation pipeline..."):
                # Read file
                audio_bytes = audio_file.read()
                
                # Call API
                result = translate_audio(
                    audio_bytes,
                    audio_source_lang,
                    audio_target_lang,
                    generate_tts,
                )
                
                if "error" in result:
                    st.error(f"Translation failed: {result['error']}")
                else:
                    st.success("✅ Translation complete!")
                    
                    # Show results
                    col_src, col_tgt = st.columns(2)
                    
                    with col_src:
                        st.markdown(f"**Original ({get_language_display(audio_source_lang)})**")
                        st.markdown(f"""<div class="translation-box">{result.get('source_text', '')}</div>""", unsafe_allow_html=True)
                    
                    with col_tgt:
                        st.markdown(f"**Translated ({get_language_display(audio_target_lang)})**")
                        st.markdown(f"""<div class="translation-box">{result.get('translated_text', '')}</div>""", unsafe_allow_html=True)
                    
                    # Play translated audio
                    if result.get("audio_base64"):
                        st.markdown("---")
                        st.markdown("### 🔊 Translated Audio")
                        audio_data = base64.b64decode(result["audio_base64"])
                        st.audio(audio_data, format="audio/mp3")
                        
                        # Download button
                        st.download_button(
                            "⬇️ Download Translated Audio",
                            audio_data,
                            file_name=f"translated_{audio_target_lang}.mp3",
                            mime="audio/mp3",
                        )
                    
                    # Metrics
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Transcription Time", f"{result.get('transcription_time', 0):.2f}s")
                    with col2:
                        st.metric("Translation Time", f"{result.get('translation_time', 0):.2f}s")

# Sidebar info
with st.sidebar:
    st.markdown("### 🌐 Translation Info")
    st.markdown("""
    **Supported Features:**
    - Text-to-text translation
    - Audio-to-text-to-audio pipeline
    - Language detection
    - 20+ language pairs
    
    **Technology:**
    - Helsinki-NLP MarianMT models
    - Pivot translation through English
    - Edge TTS for speech synthesis
    """)
    
    st.markdown("---")
    st.markdown("### 📊 Model Status")
    
    try:
        response = requests.get(f"{API_BASE}/translation/model-info", timeout=5)
        if response.ok:
            info = response.json()
            st.metric("Loaded Models", len(info.get("loaded_models", [])))
            st.metric("Total Supported Pairs", info.get("total_supported", 0))
            
            if info.get("loaded_models"):
                st.markdown("**Active:**")
                for model in info["loaded_models"][:5]:
                    st.caption(f"✅ {model}")
        else:
            st.warning("API not reachable")
    except:
        st.warning("API not connected")
