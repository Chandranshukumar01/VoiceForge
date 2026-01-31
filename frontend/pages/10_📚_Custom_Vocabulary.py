"""
📚 Custom Vocabulary
Improve transcription accuracy for specific terms, names, and acronyms.
"""

import streamlit as st
import requests
import json
import os

# Page config
st.set_page_config(page_title="Custom Vocabulary - VoiceForge", page_icon="📚", layout="wide")

API_BASE = "http://localhost:8001/api/v1"
VOCAB_FILE = "vocabulary_sets.json"

st.title("📚 Custom Vocabulary Management")
st.markdown("""
 Define **keywords, acronyms, and proper nouns** to guide the AI. 
 These words are passed to the model as an initial prompt, significantly improving recognition of domain-specific terms.
""")

# --- Helper Functions ---
def load_vocab_sets():
    if os.path.exists(VOCAB_FILE):
        try:
            with open(VOCAB_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_vocab_sets(sets):
    with open(VOCAB_FILE, "w") as f:
        json.dump(sets, f, indent=4)

# Initialize Session
if "vocab_sets" not in st.session_state:
    st.session_state.vocab_sets = load_vocab_sets()

# --- SIDEBAR: Manage Sets ---
with st.sidebar:
    st.header("Manage Sets")
    
    # Create New
    new_set_name = st.text_input("New Set Name (e.g. 'Medical')")
    if st.button("Create Set"):
        if new_set_name and new_set_name not in st.session_state.vocab_sets:
            st.session_state.vocab_sets[new_set_name] = []
            save_vocab_sets(st.session_state.vocab_sets)
            st.success(f"Created '{new_set_name}'")
            st.rerun()
        elif new_set_name:
            st.warning("Set already exists")
    
    st.divider()
    
    # Select Active Set
    set_names = list(st.session_state.vocab_sets.keys())
    selected_set = st.radio("Active Vocabulary Set", set_names) if set_names else None

# --- MAIN AREA ---
if selected_set:
    st.header(f"Editing: {selected_set}")
    
    current_words = st.session_state.vocab_sets[selected_set]
    
    # Input Area
    col1, col2 = st.columns([3, 1])
    with col1:
        new_word = st.text_input("Add word or phrase", placeholder="e.g. 'VoiceForge', 'ReLU', 'Dr. Strange'")
    with col2:
        st.write("") 
        st.write("")
        if st.button("Add Word", type="primary"):
            if new_word and new_word not in current_words:
                current_words.append(new_word)
                save_vocab_sets(st.session_state.vocab_sets)
                st.rerun()
    
    # Display Chips
    st.subheader("Current Words")
    if current_words:
        # Simple chip-like display
        cols = st.columns(4)
        for i, word in enumerate(current_words):
            if cols[i % 4].button(f"❌ {word}", key=f"del_{word}", help="Click to remove"):
                current_words.remove(word)
                save_vocab_sets(st.session_state.vocab_sets)
                st.rerun()
                
        # Prompt Preview
        st.markdown("---")
        st.subheader("Generated Prompt Preview")
        prompt_str = f"Usage context: {', '.join(current_words)}."
        st.code(prompt_str, language="text")
        st.info("This string will be passed to Whisper to bias the model towards these words.")
        
        # Test Transcription
        st.markdown("---")
        st.subheader("🧪 Test Transcription")
        
        test_file = st.file_uploader("Upload a short clip containing these words", type=["wav", "mp3"])
        
        if test_file and st.button("Transcribe efficiently"):
             with st.spinner("Transcribing with Custom Vocabulary..."):
                try:
                    files = {"file": (test_file.name, test_file.read(), test_file.type)}
                    data = {
                        "language": "en", 
                        "prompt": prompt_str # Pass the custom vocabulary prompt
                    }
                    
                    response = requests.post(f"{API_BASE}/stt/upload", files=files, data=data)
                    response.raise_for_status()
                    result = response.json()
                    
                    st.success("Transcription Complete")
                    st.write(result["text"])
                    
                    # Highlight words
                    # Simple highlight logic for visual verification
                    annotated_text = result["text"]
                    for word in current_words:
                         annotated_text = annotated_text.replace(word, f"**{word}**")
                    
                    st.markdown("### Highlighted Result:")
                    st.markdown(annotated_text)
                    
                except Exception as e:
                    st.error(f"Error: {e}")

    else:
        st.info("No words in this set yet. Add some technical terms above!")
        
    # Delete Set
    with st.expander("Danger Zone"):
        if st.button(f"Delete Set '{selected_set}'", type="secondary"):
            del st.session_state.vocab_sets[selected_set]
            save_vocab_sets(st.session_state.vocab_sets)
            st.rerun()

else:
    st.info("👈 Create or select a Vocabulary Set from the sidebar to start.")
    st.markdown("""
    ### Why use Custom Vocabulary?
    
    Standard models often struggle with:
    *   **Brand Names**: *VoiceForge, Linear, Slack*
    *   **Technical Jargon**: *k8s, ReLU, LSTM, PyTorch*
    *   **Acronyms**: *SaaS, PaaS, API*
    *   **Unique Names**: *Elowen, Kaelthas*
    
    By adding these to a set, you provide context to the AI model before it starts listening.
    """)
