"""
✂️ Audio Studio
Edit audio files: Trim, Merge, Convert.
"""

import streamlit as st
import requests
import io

# Page config
st.set_page_config(page_title="Audio Studio - VoiceForge", page_icon="✂️", layout="wide")

API_BASE = "http://localhost:8001/api/v1"

st.title("✂️ Audio Studio")
st.markdown("Simple audio editing tools powered by VoiceForge.")

tab_trim, tab_merge, tab_convert = st.tabs(["✂️ Trim", "🔗 Merge", "🔄 Convert"])

# --- TRIM TAB ---
with tab_trim:
    st.header("Trim Audio")
    trim_file = st.file_uploader("Upload Audio to Trim", type=["wav", "mp3", "m4a", "ogg"], key="trim_up")
    
    if trim_file:
        st.audio(trim_file)
        
        # Simple slider for visualization (approximate if duration unknown, but we can't get duration easily in streamlit without processing)
        # So we just ask for seconds.
        col1, col2 = st.columns(2)
        with col1:
            start_sec = st.number_input("Start Time (seconds)", min_value=0.0, step=0.1, key="trim_start")
        with col2:
            end_sec = st.number_input("End Time (seconds)", min_value=0.0, step=0.1, value=10.0, key="trim_end")
            
        if st.button("✂️ Trim Audio", type="primary"):
            if end_sec <= start_sec:
                st.error("End time must be greater than start time.")
            else:
                with st.spinner("Trimming..."):
                    try:
                        files = {"file": (trim_file.name, trim_file.getvalue(), trim_file.type)}
                        data = {"start_sec": start_sec, "end_sec": end_sec}
                        
                        response = requests.post(f"{API_BASE}/audio/trim", files=files, data=data)
                        
                        if response.status_code == 200:
                            st.success("Trimmed successfully!")
                            st.audio(response.content, format="audio/mp3") # Assuming default mp3 output from endpoint logic if unnamed
                            
                            # Download
                            st.download_button(
                                "⬇️ Download Trimmed Audio",
                                data=response.content,
                                file_name=f"trimmed_{trim_file.name}",
                                mime="audio/mpeg"
                            )
                        else:
                            st.error(f"Error: {response.text}")
                    except Exception as e:
                        st.error(f"Request failed: {e}")

# --- MERGE TAB ---
with tab_merge:
    st.header("Merge Audio Files")
    merge_files = st.file_uploader("Upload Files to Merge (in order)", type=["wav", "mp3"], accept_multiple_files=True, key="merge_up")
    
    if merge_files:
        st.write(f"selected {len(merge_files)} files.")
        
        # Reorder drag-drop not supported easily, so just list them
        for i, f in enumerate(merge_files):
            st.text(f"{i+1}. {f.name}")
            
        format_opt = st.selectbox("Output Format", ["mp3", "wav"], key="merge_fmt")
        
        if st.button("🔗 Merge Files", type="primary", disabled=len(merge_files) < 2):
            with st.spinner("Merging..."):
                try:
                    # Prepare multiple files upload
                    files_list = [("files", (f.name, f.getvalue(), f.type)) for f in merge_files]
                    data = {"format": format_opt}
                    
                    response = requests.post(f"{API_BASE}/audio/merge", files=files_list, data=data)
                    
                    if response.status_code == 200:
                        st.success("Merged successfully!")
                        st.audio(response.content)
                        st.download_button(
                            "⬇️ Download Merged Audio",
                            data=response.content,
                            file_name=f"merged_audio.{format_opt}",
                            mime=f"audio/{format_opt}"
                        )
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")

# --- CONVERT TAB ---
with tab_convert:
    st.header("Convert Format")
    conv_file = st.file_uploader("Upload Audio to Convert", type=["wav", "mp3", "ogg", "flac", "webm"], key="conv_up")
    
    if conv_file:
        target_fmt = st.selectbox("Target Format", ["mp3", "wav", "flac", "ogg"], key="conv_fmt")
        
        if st.button("🔄 Convert", type="primary"):
             with st.spinner(f"Converting to {target_fmt}..."):
                try:
                    files = {"file": (conv_file.name, conv_file.getvalue(), conv_file.type)}
                    data = {"target_format": target_fmt}
                    
                    response = requests.post(f"{API_BASE}/audio/convert", files=files, data=data)
                    
                    if response.status_code == 200:
                        st.success("Converted successfully!")
                        st.audio(response.content)
                        st.download_button(
                            f"⬇️ Download as .{target_fmt}",
                            data=response.content,
                            file_name=f"converted_{conv_file.name}.{target_fmt}",
                            mime=f"audio/{target_fmt}"
                        )
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")
