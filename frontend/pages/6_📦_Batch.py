"""
📦 Batch Processing Page
Process multiple audio files in parallel with bulk export
"""

import streamlit as st
import requests
import time
import pandas as pd
from datetime import datetime

# Page config
st.set_page_config(page_title="Batch - VoiceForge", page_icon="📦", layout="wide")

# API base URL
API_BASE = "http://localhost:8001/api/v1"

# Custom CSS
st.markdown("""
<style>
    .job-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 10px;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: bold;
    }
    .status-completed { background-color: #d1e7dd; color: #0f5132; }
    .status-processing { background-color: #cff4fc; color: #055160; }
    .status-partially_completed { background-color: #fff3cd; color: #664d03; }
    .status-failed { background-color: #f8d7da; color: #842029; }
</style>
""", unsafe_allow_html=True)


def create_batch_job(files, language, output_format):
    """Submit batch job."""
    try:
        files_payload = [
            ("files", (file.name, file.read(), file.type))
            for file in files
        ]
        
        data = {"output_format": output_format}
        if language and language != "Auto Detect":
            data["language"] = language
            
        response = requests.post(
            f"{API_BASE}/batch/transcribe",
            files=files_payload,
            data=data,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}


def get_jobs():
    """Get recent jobs."""
    try:
        response = requests.get(f"{API_BASE}/batch/jobs", timeout=5)
        if response.ok:
            return response.json()
    except:
        pass
    return []


def get_job_details(job_id):
    """Get specific job details."""
    try:
        response = requests.get(f"{API_BASE}/batch/{job_id}", timeout=5)
        if response.ok:
            return response.json()
    except:
        pass
    return None


def delete_job(job_id):
    """Delete a job."""
    try:
        requests.delete(f"{API_BASE}/batch/{job_id}", timeout=5)
        return True
    except:
        return False


# Main UI
st.title("📦 Batch Processing")
st.markdown("Transcribe multiple files at once using parallel processing.")

tab1, tab2 = st.tabs(["🚀 New Batch", "📋 History"])

# ==================== NEW BATCH ====================
with tab1:
    col_upload, col_opts = st.columns([2, 1])
    
    with col_upload:
        uploaded_files = st.file_uploader(
            "Upload Audio Files (Max 50)",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            accept_multiple_files=True,
        )
        
        if uploaded_files:
            st.info(f"Selected {len(uploaded_files)} files")
    
    with col_opts:
        st.subheader("Options")
        language = st.selectbox(
            "Language",
            ["Auto Detect", "en", "hi", "es", "fr", "de", "zh", "ja"],
            index=0,
        )
        
        output_format = st.selectbox(
            "Output Format",
            ["txt", "srt"],
            index=0,
            help="TXT for plain text, SRT for subtitles",
        )
        
        start_btn = st.button("Start Processing", type="primary", use_container_width=True, disabled=not uploaded_files)

    if start_btn and uploaded_files:
        with st.spinner("Uploading files and creating job..."):
            lang_code = None if language == "Auto Detect" else language
            result = create_batch_job(uploaded_files, lang_code, output_format)
            
            if "error" in result:
                st.error(f"Failed to start job: {result['error']}")
            else:
                st.success(f"Job started! ID: {result['job_id']}")
                st.session_state.active_job = result['job_id']
                time.sleep(1)
                st.rerun()

    # Active Job Monitor
    if "active_job" in st.session_state:
        st.markdown("---")
        st.subheader("Processing Status")
        
        job_id = st.session_state.active_job
        job = get_job_details(job_id)
        
        if job:
            # Progress Bar
            progress = job.get("progress", 0)
            st.progress(progress / 100)
            
            # Status Metrics
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Status", job.get("status", "unknown").upper())
            c2.metric("Total Files", job.get("total_files", 0))
            c3.metric("Completed", job.get("completed_files", 0))
            c4.metric("Failed", job.get("failed_files", 0))
            
            # Stop polling if complete
            if job["status"] in ["completed", "failed", "cancelled"]:
                st.success("Processing finished!")
                if job.get("has_zip"):
                    zip_url = f"{API_BASE}/batch/{job_id}/download"
                    st.markdown(f"[⬇️ Download Results (ZIP)]({zip_url})", unsafe_allow_html=True)
                del st.session_state.active_job
            else:
                time.sleep(2)
                st.rerun()
        else:
            st.warning("Job not found, clearing monitor.")
            del st.session_state.active_job

# ==================== HISTORY ====================
with tab2:
    st.subheader("Recent Jobs")
    
    if st.button("🔄 Refresh"):
        st.rerun()
    
    jobs = get_jobs()
    
    if not jobs:
        st.info("No recent jobs found.")
    else:
        # Convert to DataFrame for cleaner display
        data = []
        for j in jobs:
            data.append({
                "Job ID": j["job_id"],
                "Created": datetime.fromisoformat(j["created_at"]).strftime("%Y-%m-%d %H:%M"),
                "Files": j["total_files"],
                "Progress": f"{j['progress']}%",
                "Status": j["status"],
                "ZIP": "✅" if j["has_zip"] else "❌",
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        
        # Detailed View & Actions
        st.markdown("---")
        st.markdown("### Job Actions")
        
        selected_job = st.selectbox("Select Job", options=[j["job_id"] for j in jobs])
        
        if selected_job:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("⬇️ Download ZIP", key=f"dl_{selected_job}"):
                    # Provide direct link because streamlit buttons can't trigger downloads easily for external URLs
                    st.markdown(f"[Click here to download]({API_BASE}/batch/{selected_job}/download)")
            
            with c2:
                if st.button("🗑️ Delete Job", key=f"del_{selected_job}", type="secondary"):
                    if delete_job(selected_job):
                        st.success("Job deleted")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("Failed to delete")
