"""
VoiceForge - Speaker Diarization Page
Identify "Who said what" in audio files with visual timeline
"""

import streamlit as st
import requests
import time
from pathlib import Path
from io import BytesIO

# Page config
st.set_page_config(
    page_title="Diarize - VoiceForge",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="collapsed",  # Cleaner view
)

# Load parent CSS
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from streamlit_app import load_css, init_session_state

load_css()
init_session_state()

# Speaker colors for visualization (ROG Gaming Theme)
SPEAKER_COLORS = [
    "#ff0033",  # Crimson Red
    "#00d4ff",  # Electric Cyan
    "#ff6600",  # Neon Orange
    "#9333ea",  # Electric Purple
    "#00ff88",  # Neon Green
    "#ffaa00",  # Amber Gold
    "#ff0066",  # Hot Pink
    "#00ffcc",  # Turquoise
]

def get_api_url():
    """Get the API base URL"""
    return st.session_state.get("api_base_url", "http://127.0.0.1:8000")


def get_speaker_color(speaker: str) -> str:
    """Get consistent color for a speaker"""
    # Extract speaker number if format is SPEAKER_XX
    if speaker.startswith("SPEAKER_"):
        try:
            idx = int(speaker.split("_")[1]) % len(SPEAKER_COLORS)
            return SPEAKER_COLORS[idx]
        except:
            pass
    # Hash-based fallback
    return SPEAKER_COLORS[hash(speaker) % len(SPEAKER_COLORS)]


def render_speaker_timeline(segments: list, total_duration: float):
    """Render a visual timeline showing speaker participation"""
    if not segments or total_duration <= 0:
        return
    
    # Get unique speakers
    speakers = list(set(seg.get("speaker", "UNKNOWN") for seg in segments))
    
    st.markdown("### 📊 Speaker Timeline")
    
    # Create timeline HTML
    timeline_html = '<div style="position: relative; height: 60px; background: rgba(255,255,255,0.1); border-radius: 8px; overflow: hidden; margin: 10px 0;">'
    
    for seg in segments:
        speaker = seg.get("speaker", "UNKNOWN")
        start = seg.get("start", 0)
        end = seg.get("end", 0)
        
        left_pct = (start / total_duration) * 100
        width_pct = ((end - start) / total_duration) * 100
        color = get_speaker_color(speaker)
        
        timeline_html += f'''
        <div style="
            position: absolute;
            left: {left_pct}%;
            width: {width_pct}%;
            height: 100%;
            background: {color};
            opacity: 0.8;
        " title="{speaker}: {start:.1f}s - {end:.1f}s"></div>
        '''
    
    timeline_html += '</div>'
    
    # Legend
    legend_html = '<div style="display: flex; gap: 20px; flex-wrap: wrap; margin-top: 10px;">'
    for speaker in speakers:
        color = get_speaker_color(speaker)
        legend_html += f'''
        <div style="display: flex; align-items: center; gap: 5px;">
            <div style="width: 16px; height: 16px; background: {color}; border-radius: 4px;"></div>
            <span style="color: #e2e8f0;">{speaker}</span>
        </div>
        '''
    legend_html += '</div>'
    
    st.markdown(timeline_html + legend_html, unsafe_allow_html=True)


def render_speaker_transcript(segments: list):
    """Render transcript with color-coded speakers"""
    st.markdown("### 💬 Speaker Transcript")
    
    for seg in segments:
        speaker = seg.get("speaker", "UNKNOWN")
        text = seg.get("text", "")
        start = seg.get("start", 0)
        end = seg.get("end", 0)
        color = get_speaker_color(speaker)
        
        st.markdown(f'''
        <div style="
            display: flex;
            margin: 10px 0;
            padding: 12px;
            background: rgba(255,255,255,0.05);
            border-left: 4px solid {color};
            border-radius: 0 8px 8px 0;
        ">
            <div style="min-width: 120px;">
                <span style="
                    background: {color};
                    color: white;
                    padding: 2px 8px;
                    border-radius: 4px;
                    font-size: 12px;
                    font-weight: bold;
                ">{speaker}</span>
                <br>
                <span style="color: #64748b; font-size: 11px;">{start:.1f}s - {end:.1f}s</span>
            </div>
            <div style="flex: 1; color: #e2e8f0; padding-left: 15px;">
                {text}
            </div>
        </div>
        ''', unsafe_allow_html=True)


def render_speaker_stats(speaker_stats: dict):
    """Render speaker statistics"""
    st.markdown("### 📈 Speaker Statistics")
    
    total_time = sum(speaker_stats.values())
    
    cols = st.columns(min(len(speaker_stats), 4))
    
    for i, (speaker, duration) in enumerate(speaker_stats.items()):
        color = get_speaker_color(speaker)
        pct = (duration / total_time * 100) if total_time > 0 else 0
        
        with cols[i % len(cols)]:
            st.markdown(f'''
            <div style="
                background: linear-gradient(135deg, {color}22, {color}44);
                border: 1px solid {color};
                border-radius: 12px;
                padding: 15px;
                text-align: center;
            ">
                <div style="font-size: 14px; color: #94a3b8;">{speaker}</div>
                <div style="font-size: 24px; font-weight: bold; color: {color};">{duration:.1f}s</div>
                <div style="font-size: 12px; color: #64748b;">{pct:.1f}% of total</div>
            </div>
            ''', unsafe_allow_html=True)


def main():
    st.title("👥 Speaker Diarization")
    st.markdown("Identify **who said what** in your audio files using AI speaker recognition.")
    
    st.divider()
    
    # Upload Section
    st.markdown("""
    <div class="glass-card">
        <h3 style="margin-top: 0;">📁 Upload Audio for Diarization</h3>
        <p style="color: #94a3b8;">
            Upload an audio file to identify different speakers and their contributions.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose audio file",
        type=["wav", "mp3", "m4a", "flac", "ogg", "webm"],
        help="Upload an audio file with multiple speakers"
    )
    
    # Options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        num_speakers = st.number_input(
            "Number of Speakers (optional)",
            min_value=0,
            max_value=10,
            value=0,
            help="Set to 0 for auto-detection"
        )
    
    with col2:
        min_speakers = st.number_input(
            "Min Speakers",
            min_value=1,
            max_value=10,
            value=1,
        )
    
    with col3:
        max_speakers = st.number_input(
            "Max Speakers",
            min_value=1,
            max_value=10,
            value=5,
        )
    
    language = st.selectbox(
        "Language (optional)",
        options=["Auto-detect", "en", "es", "fr", "de", "it", "pt", "nl", "ja", "zh"],
        index=0,
    )
    
    # Noise reduction option
    preprocess = st.checkbox(
        "🔇 Enable Noise Reduction",
        value=True,
        help="Removes background noise before processing. Improves accuracy for noisy recordings."
    )
    
    # Process button
    if uploaded_file and st.button("🎤 Start Diarization", type="primary", use_container_width=True):
        # Warning about processing time
        st.warning("⏱️ **Note:** Diarization on CPU can take 5-15 minutes for longer files. First run also downloads ~500MB of AI models.")
        
        # Premium processing animation with time tracking
        processing_placeholder = st.empty()
        start_time = time.time()
        
        try:
            # Show processing animation
            def update_processing(step: str, progress: int):
                elapsed = time.time() - start_time
                minutes = int(elapsed // 60)
                seconds = int(elapsed % 60)
                processing_placeholder.markdown(f"""
                <div style="
                    background: linear-gradient(145deg, #0a0a0a 0%, #1a1a1a 100%);
                    border: 1px solid #ff0033;
                    border-radius: 12px;
                    padding: 40px;
                    text-align: center;
                    margin: 20px 0;
                    box-shadow: 0 0 30px rgba(255, 0, 51, 0.2);
                ">
                    <div style="
                        width: 60px; height: 60px; margin: 0 auto 20px;
                        border: 3px solid #2a2a2a; border-top: 3px solid #ff0033;
                        border-radius: 50%; animation: spin 1s linear infinite;
                    "></div>
                    <div style="font-family: 'Orbitron', sans-serif; font-size: 1.3rem; font-weight: 700;
                                color: #ff0033; text-transform: uppercase; letter-spacing: 3px; margin-bottom: 8px;">
                        PROCESSING
                    </div>
                    <div style="color: #888; font-size: 0.9rem; margin-bottom: 20px;">{step}</div>
                    <div style="background: #1a1a1a; border-radius: 4px; height: 6px; max-width: 250px; margin: 0 auto 15px; border: 1px solid #333;">
                        <div style="width: {progress}%; height: 100%; background: linear-gradient(90deg, #ff0033, #ff6600); border-radius: 4px;
                                    transition: width 0.3s ease; box-shadow: 0 0 10px rgba(255, 0, 51, 0.5);"></div>
                    </div>
                    <div style="display: flex; justify-content: center; gap: 40px;">
                        <div>
                            <div style="color: #00d4ff; font-family: 'Orbitron', sans-serif; font-size: 1.3rem;">{progress}%</div>
                            <div style="color: #666; font-size: 0.7rem; text-transform: uppercase;">PROGRESS</div>
                        </div>
                        <div>
                            <div style="color: #ff6600; font-family: 'Orbitron', sans-serif; font-size: 1.3rem;">{minutes:02d}:{seconds:02d}</div>
                            <div style="color: #666; font-size: 0.7rem; text-transform: uppercase;">ELAPSED</div>
                        </div>
                    </div>
                </div>
                <style>@keyframes spin {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}</style>
                """, unsafe_allow_html=True)
            
            update_processing("Uploading audio...", 10)
            
            # Prepare request
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "audio/wav")}
            data = {
                "min_speakers": min_speakers,
                "max_speakers": max_speakers,
                "preprocess": preprocess,
            }
            
            if num_speakers > 0:
                data["num_speakers"] = num_speakers
            
            if language != "Auto-detect":
                data["language"] = language
            
            update_processing("AI is analyzing audio (this takes time)...", 30)
            
            # Call API with long timeout
            response = requests.post(
                f"{get_api_url()}/api/v1/stt/upload/diarize",
                files=files,
                data=data,
                timeout=900,  # 15 minute timeout
            )
            response.raise_for_status()
            result = response.json()
            
            # Show completion
            elapsed = time.time() - start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            processing_placeholder.markdown(f"""
            <div style="background: linear-gradient(145deg, #0a0a0a 0%, #0d1a0d 100%); border: 1px solid #00ff88;
                        border-radius: 12px; padding: 40px; text-align: center; margin: 20px 0;
                        box-shadow: 0 0 30px rgba(0, 255, 136, 0.2);">
                <div style="width: 60px; height: 60px; margin: 0 auto 20px; background: linear-gradient(135deg, #00ff88, #00cc6a);
                            border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 2rem;">✓</div>
                <div style="font-family: 'Orbitron', sans-serif; font-size: 1.3rem; color: #00ff88;
                            text-transform: uppercase; letter-spacing: 3px; margin-bottom: 8px;">COMPLETE</div>
                <div style="color: #888; font-size: 0.9rem;">Processed in {minutes:02d}:{seconds:02d}</div>
            </div>
            """, unsafe_allow_html=True)
            
            time.sleep(1)  # Brief pause to show success
            
            # Store in session
            st.session_state.diarization_result = result
            st.rerun()
            
        except requests.exceptions.Timeout:
            st.error("⏱️ Request timed out. Diarization takes a long time on CPU. Try with a shorter audio file (<30 seconds).")
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API server. Make sure backend is running.")
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ API Error: {e.response.text if e.response else str(e)}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
    
    # Display results
    if "diarization_result" in st.session_state and st.session_state.diarization_result:
        result = st.session_state.diarization_result
        
        st.divider()
        st.markdown("## 🎉 Diarization Results")
        
        segments = result.get("segments", [])
        speaker_stats = result.get("speaker_stats", {})
        detected_lang = result.get("language", "unknown")
        
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🗣️ Speakers", len(speaker_stats))
        with col2:
            st.metric("📝 Segments", len(segments))
        with col3:
            st.metric("🌍 Language", detected_lang.upper())
        
        st.divider()
        
        # Calculate total duration
        total_duration = max((seg.get("end", 0) for seg in segments), default=0)
        
        # Timeline
        render_speaker_timeline(segments, total_duration)
        
        st.divider()
        
        # Speaker stats
        if speaker_stats:
            render_speaker_stats(speaker_stats)
        
        st.divider()
        
        # Transcript
        if segments:
            render_speaker_transcript(segments)
        
        # Export options
        st.divider()
        col1, col2 = st.columns(2)
        
        with col1:
            # Export as text
            transcript_text = "\n".join([
                f"[{seg.get('start', 0):.1f}s - {seg.get('end', 0):.1f}s] {seg.get('speaker', 'UNKNOWN')}: {seg.get('text', '')}"
                for seg in segments
            ])
            st.download_button(
                "📥 Download Transcript (TXT)",
                data=transcript_text,
                file_name="diarization_transcript.txt",
                mime="text/plain",
                use_container_width=True,
            )
        
        with col2:
            # Export as JSON
            import json
            st.download_button(
                "📥 Download Full Data (JSON)",
                data=json.dumps(result, indent=2),
                file_name="diarization_result.json",
                mime="application/json",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
