"""
VoiceForge - History Page
View and manage transcription history
"""

import streamlit as st
from pathlib import Path
from datetime import datetime

# Page config
st.set_page_config(
    page_title="History - VoiceForge",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Load parent CSS
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from streamlit_app import load_css, init_session_state

load_css()
init_session_state()


def format_timestamp(ts: str) -> str:
    """Format timestamp for display"""
    try:
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y at %I:%M %p")
    except:
        return ts


def render_empty_state():
    """Render empty state when no history"""
    st.markdown("""
    <div style="text-align: center; padding: 60px 20px;">
        <div style="font-size: 4rem; margin-bottom: 20px;">📭</div>
        <h2 style="color: #f8fafc; margin-bottom: 10px;">No Transcriptions Yet</h2>
        <p style="color: #94a3b8; max-width: 400px; margin: 0 auto;">
            Your transcription history will appear here. 
            Start by uploading an audio file or recording your voice.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎤 Start Transcribing", use_container_width=True):
            st.switch_page("pages/1_🎤_Transcribe.py")


def render_transcript_card(transcript: dict, index: int):
    """Render a single transcript card"""
    text = transcript.get("text", "")
    language = transcript.get("language", "en-US")
    timestamp = transcript.get("timestamp", "Unknown")
    words = transcript.get("words", [])
    
    # Preview text (first 200 chars)
    preview = text[:200] + "..." if len(text) > 200 else text
    word_count = len(text.split())
    
    # Language flag
    flags = {
        "en-US": "🇺🇸", "en-GB": "🇬🇧", "es-ES": "🇪🇸", "es-MX": "🇲🇽",
        "fr-FR": "🇫🇷", "de-DE": "🇩🇪", "ja-JP": "🇯🇵", "ko-KR": "🇰🇷",
        "zh-CN": "🇨🇳", "hi-IN": "🇮🇳",
    }
    flag = flags.get(language, "🌐")
    
    with st.container():
        st.markdown(f"""
        <div class="glass-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 1.5rem;">{flag}</span>
                    <div>
                        <div style="font-weight: 600; color: #f8fafc;">Transcript #{index + 1}</div>
                        <div style="font-size: 0.85rem; color: #94a3b8;">{format_timestamp(timestamp)}</div>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.9rem; color: #818cf8;">{word_count} words</div>
                    <div style="font-size: 0.85rem; color: #94a3b8;">{language}</div>
                </div>
            </div>
            <div style="color: #cbd5e1; line-height: 1.6; margin-bottom: 12px;">
                {preview}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("👁️ View", key=f"view_{index}", use_container_width=True):
                st.session_state[f"expanded_{index}"] = not st.session_state.get(f"expanded_{index}", False)
        
        with col2:
            st.download_button(
                "📥 TXT",
                data=text,
                file_name=f"transcript_{index + 1}.txt",
                mime="text/plain",
                key=f"download_{index}",
                use_container_width=True,
            )
        
        with col3:
            if st.button("🔊 TTS", key=f"tts_{index}", use_container_width=True):
                st.session_state["tts_text"] = text[:1000]  # Limit for TTS
                st.switch_page("pages/2_🔊_Synthesize.py")
        
        with col4:
            if st.button("🗑️ Delete", key=f"delete_{index}", use_container_width=True):
                st.session_state.transcription_history.pop(index)
                st.rerun()
        
        # Expanded view
        if st.session_state.get(f"expanded_{index}", False):
            with st.expander("Full Transcript", expanded=True):
                edited = st.text_area(
                    "Edit transcript",
                    value=text,
                    height=300,
                    key=f"edit_{index}",
                    label_visibility="collapsed",
                )
                
                if edited != text:
                    if st.button("💾 Save Changes", key=f"save_{index}"):
                        st.session_state.transcription_history[index]["text"] = edited
                        st.success("Saved!")
                        st.rerun()
                
                if words:
                    st.markdown("#### Word Timestamps")
                    word_data = [
                        {
                            "Word": w.get("word", ""),
                            "Start": f"{w.get('start_time', 0):.2f}s",
                            "End": f"{w.get('end_time', 0):.2f}s",
                        }
                        for w in words[:30]
                    ]
                    st.dataframe(word_data, use_container_width=True, hide_index=True)
        
        st.markdown("<div style='margin-bottom: 16px;'></div>", unsafe_allow_html=True)


from services.api_client import get_api_client

# ... (imports)

def main():
    """Main page function"""
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="margin: 0;">📜 Transcription History</h1>
        <p style="color: #94a3b8;">View, edit, and export your past transcriptions</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Fetch history from API or Session
    api = get_api_client(st.session_state.get("api_base_url", "http://localhost:8001"))
    history = []
    
    try:
        history = api.list_transcripts()
        # Adapt API response to session format if needed
        for t in history:
            t["timestamp"] = t.get("created_at")
    except Exception as e:
        # Fallback to session
        history = st.session_state.transcription_history
    
    # Helper to export using API
    def download_export(id, format):
        try:
            return api.export_transcript(id, format)
        except:
            return None

    # Stats
    # ... (render_stats logic needs to use `history` passed to it or session)
    # Refactoring render_stats to take `history` argument would be cleaner but let's just patch it
    
    total_words = sum(len(t.get("text", "") or "").split() for t in history)
    languages_used = set(t.get("language", "en-US") for t in history)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("📝 Total Transcripts", len(history))
    with col2: st.metric("🔤 Total Words", f"{total_words:,}")
    with col3: st.metric("🌍 Languages", len(languages_used))
    with col4: st.metric("📊 Avg Words", total_words // len(history) if history else 0)

    st.divider()
    
    if not history:
        render_empty_state()
        return
    
    # ... (Search and filter logic) -> same as before but using `history` variable
    
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        search = st.text_input("🔍 Search", placeholder="Search transcripts...", label_visibility="collapsed")
    with col2:
        sort_options = ["Newest First", "Oldest First", "Most Words", "Least Words"]
        sort_by = st.selectbox("Sort", options=sort_options, label_visibility="collapsed")
    
    # Filter
    filtered_history = history
    if search:
        filtered_history = [t for t in history if search.lower() in (t.get("text", "") or "").lower()]
    
    # Sort
    if sort_by == "Newest First":
        # API returns newest first usually, but session might not
        filtered_history.sort(key=lambda t: t.get("timestamp", "") or "", reverse=True)
    elif sort_by == "Oldest First":
        filtered_history.sort(key=lambda t: t.get("timestamp", "") or "")
    elif sort_by == "Most Words":
        filtered_history.sort(key=lambda t: len((t.get("text", "") or "").split()), reverse=True)
    elif sort_by == "Least Words":
        filtered_history.sort(key=lambda t: len((t.get("text", "") or "").split()))

    st.divider()

    # Display
    if filtered_history:
        for i, transcript in enumerate(filtered_history):
            index = i # just for unique key
            t_id = transcript.get("id")
            
            # Use specific renderer for API items (with analysis/PDF export)
            text = transcript.get("text", "")
            language = transcript.get("language", "en-US")
            timestamp = transcript.get("timestamp", "Unknown")
            
            flags = {
                "en-US": "🇺🇸", "en-GB": "🇬🇧", "es-ES": "🇪🇸", "es-MX": "🇲🇽",
                "fr-FR": "🇫🇷", "de-DE": "🇩🇪", "ja-JP": "🇯🇵", "ko-KR": "🇰🇷",
                "zh-CN": "🇨🇳", "hi-IN": "🇮🇳",
            }
            flag = flags.get(language, "🌐")
            
            with st.container():
                st.markdown(f"""
                <div class="glass-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                        <div style="display: flex; align-items: center; gap: 12px;">
                            <span style="font-size: 1.5rem;">{flag}</span>
                            <div>
                                <div style="font-weight: 600; color: #f8fafc;">Transcript #{index + 1}</div>
                                <div style="font-size: 0.85rem; color: #94a3b8;">{format_timestamp(str(timestamp))}</div>
                            </div>
                        </div>
                    </div>
                    <div style="color: #cbd5e1; line-height: 1.6; margin-bottom: 12px;">
                        {(text[:200] + "...") if len(text) > 200 else text}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Buttons row
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    if st.button("👁️ View / Analyze", key=f"view_{index}"):
                        st.session_state[f"expanded_{index}"] = not st.session_state.get(f"expanded_{index}", False)
                with c2:
                    if t_id:
                        # API Export
                        if st.button("📥 PDF/SRT", key=f"dl_opts_{index}"):
                            st.session_state[f"show_dl_{index}"] = not st.session_state.get(f"show_dl_{index}", False)
                    else:
                        st.download_button("📥 TXT", text, f"transcript_{index}.txt")
                with c3:
                    if st.button("🔊 TTS", key=f"tts_{index}"):
                        st.session_state["tts_text"] = text[:1000]
                        st.switch_page("pages/2_🔊_Synthesize.py")
                
                # Expanded view
                if st.session_state.get(f"expanded_{index}", False):
                    with st.expander("Details", expanded=True):
                        st.text_area("Full Text", text, height=200, key=f"full_{index}")
                        
                        if t_id:
                            # Run Analysis Button
                            if st.button("🧠 Run AI Analysis", key=f"analyze_{t_id}"):
                                with st.spinner("Analyzing..."):
                                    try:
                                        res = api.analyze_transcript(t_id)
                                        st.json(res["analysis"])
                                        st.success("Analysis complete")
                                    except Exception as e:
                                        st.error(f"Analysis failed: {e}")
                                        
                # Download Options
                if st.session_state.get(f"show_dl_{index}", False) and t_id:
                    with st.expander("Download Options", expanded=True):
                        dc1, dc2, dc3, dc4 = st.columns(4)
                        with dc1:
                            if st.button("PDF", key=f"pdf_{t_id}"):
                                data = download_export(t_id, "pdf")
                                if data: st.download_button("Click to Save PDF", data, f"transcript_{t_id}.pdf", "application/pdf")
                        with dc2:
                            if st.button("SRT", key=f"srt_{t_id}"):
                                data = download_export(t_id, "srt")
                                if data: st.download_button("Click to Save SRT", data.decode(), f"transcript_{t_id}.srt")

    else:
        st.info("No transcripts found.")


if __name__ == "__main__":
    main()
