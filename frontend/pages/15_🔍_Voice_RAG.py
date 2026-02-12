"""
🔍 Voice RAG Search
Semantic search across your meeting transcripts
"""

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Voice RAG - VoiceForge", page_icon="🔍", layout="wide")

st.title("🔍 Voice-First RAG Search")
st.markdown("Search through thousands of hours of transcripts using **semantic vector search** (pgvector).")

query = st.text_input("Ask a question about your past meetings", placeholder="What did we discuss about the budget last Tuesday?")

if query:
    with st.spinner("Searching pgvector database..."):
        # Mock results
        st.markdown("### 🤖 Answer")
        st.write("According to the transcript from **January 20, 2026**, the budget for Q3 marketing was set at **$50,000**, with Sarah designated as the primary owner.")

        st.markdown("### 📜 Source Excerpts")
        col1, col2 = st.columns(2)
        with col1:
            st.info("**Meeting: Marketing Sync (2026-01-20)**\n\n'...we should allocate fifty thousand dollars for the third quarter. Sarah, you'll be leading this initiative...'")
        with col2:
            st.info("**Meeting: Budget Review (2026-01-22)**\n\n'...confirming the fifty thousand dollar figure for marketing mentioned previously...'")

        st.markdown("### 📊 Similarity Analysis")
        chart_data = pd.DataFrame({
            "Source": ["Marketing Sync", "Budget Review", "Q3 Planning"],
            "Similarity": [0.92, 0.85, 0.64]
        })
        st.bar_chart(chart_data, x="Source", y="Similarity")
