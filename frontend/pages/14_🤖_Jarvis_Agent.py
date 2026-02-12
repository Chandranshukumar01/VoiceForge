"""
🤖 Jarvis Agent
Real-Time Voice AI Interface
"""

import streamlit as st
import time

st.set_page_config(page_title="Jarvis Agent - VoiceForge", page_icon="🤖", layout="wide")

st.title("🤖 Jarvis AI Agent")
st.markdown("Your local-first, voice-controlled AI assistant powered by **Pipecat + Llama 3.2**.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Mode Selection
col_mode, col_voice = st.columns(2)
with col_mode:
    mode = st.radio("Agent Mode", ["Conversation", "Task Execution", "Voice RAG Search"], horizontal=True)
with col_voice:
    voice = st.selectbox("Jarvis Voice", ["Adam (Male)", "Bella (Female)", "Sarah (Energetic)", "Michael (Natural)"])

# Chat Interface
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("How can I help you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        # Mock streaming from Ollama
        mock_response = "I've analyzed your request. I can help you search through your past meeting transcripts or synthesize a response in your cloned voice."
        for chunk in mock_response.split():
            full_response += chunk + " "
            time.sleep(0.05)
            message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})

# Voice Controls
st.markdown("---")
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("🎤 Start Listening", type="primary", use_container_width=True):
        st.info("Listening for command...")
with c2:
    if st.button("🔊 Repeat Last Response", use_container_width=True):
        st.success("Synthesizing with Kokoro...")
with c3:
    if st.button("🧹 Clear Context", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
