"""
VoiceForge - Text-to-Speech Page
Convert text to natural speech with voice customization
"""

import streamlit as st
import requests
import base64
from pathlib import Path
from io import BytesIO

# Page config
st.set_page_config(
    page_title="Synthesize - VoiceForge",
    page_icon="🔊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Load parent CSS
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from streamlit_app import load_css, init_session_state

load_css()
init_session_state()

# Language and voice data
LANGUAGES = [
    ("🇺🇸", "English (US)", "en-US"),
    ("🇬🇧", "English (UK)", "en-GB"),
    ("🇪🇸", "Spanish (Spain)", "es-ES"),
    ("🇲🇽", "Spanish (Mexico)", "es-MX"),
    ("🇫🇷", "French", "fr-FR"),
    ("🇩🇪", "German", "de-DE"),
    ("🇯🇵", "Japanese", "ja-JP"),
    ("🇰🇷", "Korean", "ko-KR"),
    ("🇨🇳", "Chinese (Mandarin)", "zh-CN"),
    ("🇮🇳", "Hindi", "hi-IN"),
]

# Sample texts for each language
SAMPLE_TEXTS = {
    "en-US": "Hello! Welcome to VoiceForge. This is a demonstration of our text-to-speech capabilities.",
    "en-GB": "Hello! Welcome to VoiceForge. This is a demonstration of our text-to-speech capabilities.",
    "es-ES": "¡Hola! Bienvenido a VoiceForge. Esta es una demostración de nuestras capacidades de texto a voz.",
    "es-MX": "¡Hola! Bienvenido a VoiceForge. Esta es una demostración de nuestras capacidades de texto a voz.",
    "fr-FR": "Bonjour! Bienvenue sur VoiceForge. Ceci est une démonstration de nos capacités de synthèse vocale.",
    "de-DE": "Hallo! Willkommen bei VoiceForge. Dies ist eine Demonstration unserer Text-zu-Sprache-Funktionen.",
    "ja-JP": "こんにちは！VoiceForgeへようこそ。これは音声合成機能のデモンストレーションです。",
    "ko-KR": "안녕하세요! VoiceForge에 오신 것을 환영합니다. 이것은 텍스트 음성 변환 기능의 데모입니다.",
    "zh-CN": "你好！欢迎使用VoiceForge。这是我们文字转语音功能的演示。",
    "hi-IN": "नमस्ते! VoiceForge में आपका स्वागत है। यह हमारी टेक्स्ट-टू-स्पीच क्षमताओं का प्रदर्शन है।",
}


def get_api_url():
    """Get the API base URL from session state"""
    return st.session_state.get("api_base_url", "http://localhost:8001")


def get_voices(language: str = None) -> list:
    """Fetch available voices from the API"""
    try:
        url = f"{get_api_url()}/api/v1/tts/voices"
        if language:
            url = f"{get_api_url()}/api/v1/tts/voices/{language}"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return data.get("voices", [])
    except:
        # Return mock data if API unavailable
        return []


def synthesize_speech(text: str, language: str, voice: str, speed: float, pitch: float, audio_format: str = "MP3") -> dict:
    """
    Send text to backend for synthesis
    
    Args:
        text: Text to synthesize
        language: Language code
        voice: Voice name
        speed: Speaking rate (0.25-4.0)
        pitch: Voice pitch (-20 to 20)
        audio_format: Output format (MP3, LINEAR16, OGG_OPUS)
    
    Returns:
        Synthesis response with base64 audio
    """
    url = f"{get_api_url()}/api/v1/tts/synthesize"
    
    payload = {
        "text": text,
        "language": language,
        "voice": voice,
        "speaking_rate": speed,
        "pitch": pitch,
        "audio_encoding": audio_format,
    }
    
    response = requests.post(url, json=payload, timeout=60)
    response.raise_for_status()
    
    return response.json()


def render_text_input():
    """Render the text input section"""
    st.markdown("""
    <div class="glass-card">
        <h3 style="margin-top: 0;">✍️ Enter Text</h3>
        <p style="color: #94a3b8;">
            Type or paste the text you want to convert to speech. Maximum 5000 characters.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get current language for sample text
    current_lang = st.session_state.get("selected_language", "en-US")
    default_text = SAMPLE_TEXTS.get(current_lang, SAMPLE_TEXTS["en-US"])
    
    text = st.text_area(
        "Text to synthesize",
        value=default_text,
        height=200,
        max_chars=5000,
        label_visibility="collapsed",
        placeholder="Enter your text here...",
    )
    
    # Character count
    char_count = len(text)
    char_color = "#10b981" if char_count <= 4000 else "#f59e0b" if char_count <= 4500 else "#ef4444"
    st.markdown(f"""
    <div style="text-align: right; color: {char_color}; font-size: 0.85rem;">
        {char_count:,} / 5,000 characters
    </div>
    """, unsafe_allow_html=True)
    
    return text


def render_voice_selection():
    """Render voice and language selection"""
    st.markdown("### 🎭 Voice Selection")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Language selection
        language_options = [f"{flag} {name}" for flag, name, code in LANGUAGES]
        language_codes = [code for _, _, code in LANGUAGES]
        
        selected_idx = 0
        if st.session_state.selected_language in language_codes:
            selected_idx = language_codes.index(st.session_state.selected_language)
        
        selected_lang_display = st.selectbox(
            "🌍 Language",
            options=language_options,
            index=selected_idx,
        )
        
        selected_lang_idx = language_options.index(selected_lang_display)
        selected_language = language_codes[selected_lang_idx]
        st.session_state.selected_language = selected_language
    
    with col2:
        # Voice selection
        voices = get_voices(selected_language)
        
        if voices:
            voice_options = [
                f"{v.get('display_name', v.get('name', 'Unknown'))} ({v.get('voice_type', 'Standard')})"
                for v in voices
            ]
            voice_names = [v.get("name", "") for v in voices]
            
            selected_voice_display = st.selectbox(
                "🎤 Voice",
                options=voice_options,
                index=0,
            )
            
            voice_idx = voice_options.index(selected_voice_display)
            selected_voice = voice_names[voice_idx]
        else:
            st.info("No voices available. Make sure the API is running.")
            selected_voice = None
            
            # Provide a default voice name based on language
            default_voices = {
                "en-US": "en-US-Wavenet-D",
                "en-GB": "en-GB-Wavenet-A",
                "es-ES": "es-ES-Wavenet-B",
                "fr-FR": "fr-FR-Wavenet-A",
                "de-DE": "de-DE-Wavenet-A",
                "ja-JP": "ja-JP-Wavenet-A",
            }
            selected_voice = default_voices.get(selected_language, f"{selected_language}-Wavenet-A")
    
    return selected_language, selected_voice


def render_voice_settings():
    """Render voice customization settings"""
    st.markdown("### ⚙️ Voice Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        speed = st.slider(
            "🏃 Speaking Rate",
            min_value=0.25,
            max_value=4.0,
            value=st.session_state.get("tts_speed", 1.0),
            step=0.1,
            help="How fast the voice speaks (1.0 = normal)"
        )
        st.session_state.tts_speed = speed
        
        # Speed indicator
        if speed < 0.8:
            st.caption("🐢 Slow")
        elif speed > 1.5:
            st.caption("🐇 Fast")
        else:
            st.caption("🚶 Normal")
    
    with col2:
        pitch = st.slider(
            "🎵 Pitch",
            min_value=-20.0,
            max_value=20.0,
            value=st.session_state.get("tts_pitch", 0.0),
            step=1.0,
            help="Voice pitch adjustment in semitones"
        )
        st.session_state.tts_pitch = pitch
        
        # Pitch indicator
        if pitch < -5:
            st.caption("🔽 Lower")
        elif pitch > 5:
            st.caption("🔼 Higher")
        else:
            st.caption("➡️ Normal")
    
    with col3:
        audio_format = st.selectbox(
            "📁 Audio Format",
            options=["MP3", "WAV", "OGG"],
            index=0,
            help="Output audio format"
        )
        
        # Map display names to API values
        format_map = {
            "MP3": "MP3",
            "WAV": "LINEAR16",
            "OGG": "OGG_OPUS",
        }
        audio_format = format_map.get(audio_format, "MP3")
    
    return speed, pitch, audio_format


def render_audio_result(audio_base64: str, audio_format: str, metadata: dict):
    """Render the synthesized audio result"""
    st.markdown("### 🔊 Synthesized Audio")
    
    # Decode audio
    audio_bytes = base64.b64decode(audio_base64)
    
    # Display audio player
    mime_types = {
        "MP3": "audio/mpeg",
        "LINEAR16": "audio/wav",
        "OGG_OPUS": "audio/ogg",
    }
    mime_type = mime_types.get(audio_format, "audio/mpeg")
    
    st.audio(audio_bytes, format=mime_type)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        size_kb = metadata.get("audio_size", 0) / 1024
        st.metric("📦 Size", f"{size_kb:.1f} KB")
    
    with col2:
        duration = metadata.get("duration_estimate", 0)
        st.metric("⏱️ Duration", f"{duration:.1f}s")
    
    with col3:
        st.metric("🎤 Voice", metadata.get("voice_used", "").split("-")[-1])
    
    with col4:
        proc_time = metadata.get("processing_time", 0)
        st.metric("⚡ Processing", f"{proc_time:.2f}s")
    
    st.divider()
    
    # Download button
    file_extensions = {
        "MP3": "mp3",
        "LINEAR16": "wav",
        "OGG_OPUS": "ogg",
    }
    file_ext = file_extensions.get(audio_format, "mp3")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.download_button(
            "📥 Download Audio",
            data=audio_bytes,
            file_name=f"voiceforge_speech.{file_ext}",
            mime=mime_type,
            use_container_width=True,
        )
    
    with col2:
        if st.button("🔄 New", use_container_width=True):
            st.session_state.pop("last_synthesis", None)
            st.rerun()


def render_voice_gallery():
    """Render a gallery of sample voices"""
    st.markdown("### 🎧 Voice Gallery")
    st.caption("Click on a voice to hear a preview (requires API connection)")
    
    # Get all voices
    voices = get_voices()
    
    if not voices:
        st.info("Voice gallery requires API connection. Start the backend to see available voices.")
        return
    
    # Group by language
    voices_by_lang = {}
    for voice in voices:
        lang = voice.get("language_code", "unknown")
        if lang not in voices_by_lang:
            voices_by_lang[lang] = []
        voices_by_lang[lang].append(voice)
    
    # Display tabs for each language
    tabs = st.tabs([f"{LANGUAGES[i][0]} {LANGUAGES[i][1]}" for i in range(min(5, len(LANGUAGES)))])
    
    for i, tab in enumerate(tabs):
        with tab:
            lang_code = LANGUAGES[i][2]
            lang_voices = voices_by_lang.get(lang_code, [])
            
            if lang_voices:
                cols = st.columns(3)
                for j, voice in enumerate(lang_voices[:6]):
                    with cols[j % 3]:
                        voice_type = voice.get("voice_type", "Standard")
                        gender = voice.get("ssml_gender", "NEUTRAL")
                        
                        # Voice card
                        st.markdown(f"""
                        <div class="glass-card" style="padding: 12px; text-align: center;">
                            <div style="font-size: 1.5rem;">
                                {"👩" if gender == "FEMALE" else "👨" if gender == "MALE" else "🧑"}
                            </div>
                            <div style="font-weight: 600; margin: 8px 0;">
                                {voice.get("name", "").split("-")[-1]}
                            </div>
                            <div style="font-size: 0.8rem; color: #94a3b8;">
                                {voice_type}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.caption("No voices available for this language")


def main():
    """Main page function"""
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="margin: 0;">🔊 Text to Speech</h1>
        <p style="color: #94a3b8;">Convert text to natural-sounding speech with AI voices</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Text input
        text = render_text_input()
        
        st.divider()
        
        # Voice selection
        language, voice = render_voice_selection()
        
        # Voice settings
        speed, pitch, audio_format = render_voice_settings()
    
    with col2:
        # Voice gallery
        render_voice_gallery()
    
    st.divider()
    
    # Synthesize button
    if text and voice:
        if st.button("🎵 Synthesize Speech", type="primary", use_container_width=True):
            with st.spinner("Generating speech... This may take a moment."):
                try:
                    result = synthesize_speech(
                        text=text,
                        language=language,
                        voice=voice,
                        speed=speed,
                        pitch=pitch,
                        audio_format=audio_format,
                    )
                    
                    # Store result
                    st.session_state.last_synthesis = result
                    
                    # Render result
                    render_audio_result(
                        result.get("audio_content", ""),
                        result.get("encoding", audio_format),
                        result,
                    )
                    
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API server. Make sure the backend is running at " + get_api_url())
                except requests.exceptions.HTTPError as e:
                    st.error(f"❌ API Error: {e.response.text if e.response else str(e)}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    else:
        st.info("👆 Enter text and select a voice to get started")
    
    # Show previous result if exists
    if "last_synthesis" in st.session_state and st.session_state.last_synthesis:
        result = st.session_state.last_synthesis
        if not text or len(text) < 10:  # Don't show if actively working
            st.divider()
            st.markdown("### 📜 Last Synthesis")
            render_audio_result(
                result.get("audio_content", ""),
                result.get("encoding", "MP3"),
                result,
            )


if __name__ == "__main__":
    main()
