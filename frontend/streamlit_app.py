"""
VoiceForge - Streamlit Main Application
Premium Speech-to-Text & Text-to-Speech Interface
"""

import streamlit as st
from pathlib import Path
from frontend.services.api_client import get_api_client

# Page configuration - must be first Streamlit command
st.set_page_config(
    page_title="VoiceForge",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="collapsed",  # Sidebar hidden by default - cleaner view
    menu_items={
        "Get Help": "https://github.com/yourusername/voiceforge",
        "Report a bug": "https://github.com/yourusername/voiceforge/issues",
        "About": "VoiceForge - Production-grade Speech-to-Text & Text-to-Speech"
    }
)

# Load custom CSS
def load_css():
    """Load custom CSS styles"""
    import streamlit.components.v1 as components
    css_file = Path(__file__).parent / "assets" / "styles.css"
    if css_file.exists():
        with open(css_file) as f:
            css = f.read()
            # Inject CSS
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            
            # Dynamic Theme Injection - use components.html for proper JS execution
            theme = st.session_state.get("theme", "dark")
            components.html(f"""
            <script>
                // Apply theme to parent document
                const parentDoc = window.parent.document;
                parentDoc.documentElement.setAttribute('data-theme', '{theme}');
                
                // Also apply to stApp container
                const stApp = parentDoc.querySelector('.stApp');
                if (stApp) stApp.setAttribute('data-theme', '{theme}');
            </script>
            """, height=0, width=0)
    else:
        # Inline fallback CSS
        st.markdown("""
        <style>
        /* VoiceForge Premium Theme */
        
        /* Root variables */
        :root {
            --primary: #6366f1;
            --primary-light: #818cf8;
            --primary-dark: #4f46e5;
            --secondary: #ec4899;
            --accent: #06b6d4;
            --success: #10b981;
            --warning: #f59e0b;
            --error: #ef4444;
            --bg-dark: #0f172a;
            --bg-card: #1e293b;
            --bg-card-hover: #334155;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --border: #334155;
            --gradient-1: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%);
            --gradient-2: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        }
        
        /* Dark theme adjustments */
        .stApp {
            background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
            border-right: 1px solid #334155;
        }
        
        [data-testid="stSidebar"] .stMarkdown h1 {
            background: linear-gradient(135deg, #6366f1, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }
        
        /* Cards */
        .glass-card {
            background: rgba(30, 41, 59, 0.8);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(99, 102, 241, 0.2);
            border-radius: 16px;
            padding: 24px;
            margin: 12px 0;
            transition: all 0.3s ease;
        }
        
        .glass-card:hover {
            border-color: rgba(99, 102, 241, 0.5);
            box-shadow: 0 8px 32px rgba(99, 102, 241, 0.15);
            transform: translateY(-2px);
        }
        
        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 24px;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.4);
        }
        
        /* Primary button */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #6366f1 0%, #ec4899 100%);
        }
        
        /* File uploader */
        [data-testid="stFileUploader"] {
            background: rgba(30, 41, 59, 0.6);
            border: 2px dashed #4f46e5;
            border-radius: 16px;
            padding: 32px;
            transition: all 0.3s ease;
        }
        
        [data-testid="stFileUploader"]:hover {
            border-color: #818cf8;
            background: rgba(99, 102, 241, 0.1);
        }
        
        /* Select boxes */
        .stSelectbox > div > div {
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid #334155;
            border-radius: 12px;
        }
        
        /* Text areas */
        .stTextArea > div > div > textarea {
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid #334155;
            border-radius: 12px;
            color: #f8fafc;
        }
        
        /* Sliders */
        .stSlider > div > div > div {
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
        }
        
        /* Metrics */
        [data-testid="stMetric"] {
            background: rgba(30, 41, 59, 0.6);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 16px;
        }
        
        [data-testid="stMetricValue"] {
            background: linear-gradient(135deg, #6366f1, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: transparent;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: rgba(30, 41, 59, 0.6);
            border-radius: 12px;
            border: 1px solid transparent;
            color: #94a3b8;
            transition: all 0.3s ease;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(99, 102, 241, 0.2);
            border-color: rgba(99, 102, 241, 0.3);
            color: #f8fafc;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
            color: white !important;
        }
        
        /* Progress bars */
        .stProgress > div > div > div {
            background: linear-gradient(135deg, #6366f1, #ec4899);
        }
        
        /* Expanders */
        .streamlit-expanderHeader {
            background: rgba(30, 41, 59, 0.6);
            border-radius: 12px;
            border: 1px solid #334155;
        }
        
        /* Audio player */
        audio {
            width: 100%;
            border-radius: 12px;
            background: #1e293b;
        }
        
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #0f172a;
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            border-radius: 4px;
        }
        
        /* Animations */
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        @keyframes gradient-shift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .animate-pulse {
            animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }
        
        /* Hero section */
        .hero-title {
            font-size: 3.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 30%, #ec4899 60%, #06b6d4 100%);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradient-shift 5s ease infinite;
            margin-bottom: 0;
        }
        
        .hero-subtitle {
            font-size: 1.25rem;
            color: #94a3b8;
            margin-top: 8px;
        }
        
        /* Feature cards */
        .feature-icon {
            font-size: 2.5rem;
            margin-bottom: 12px;
        }
        
        .feature-title {
            font-size: 1.25rem;
            font-weight: 600;
            color: #f8fafc;
            margin-bottom: 8px;
        }
        
        .feature-desc {
            color: #94a3b8;
            font-size: 0.95rem;
        }
        
        /* Status badges */
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 500;
        }
        
        .status-success {
            background: rgba(16, 185, 129, 0.2);
            color: #10b981;
            border: 1px solid rgba(16, 185, 129, 0.3);
        }
        
        .status-processing {
            background: rgba(99, 102, 241, 0.2);
            color: #818cf8;
            border: 1px solid rgba(99, 102, 241, 0.3);
        }
        
        .status-error {
            background: rgba(239, 68, 68, 0.2);
            color: #ef4444;
            border: 1px solid rgba(239, 68, 68, 0.3);
        }
        </style>
        """, unsafe_allow_html=True)


    # ... (Keep existing imports and config) ...

    # Quick start guide
    with st.expander("🚀 Quick Start Guide", expanded=False):
        st.markdown("""
        ### Getting Started with VoiceForge
        # ... (content) ...
        """)


def render_pricing():
    """Render pricing tiers"""
    st.markdown("""
    <div style="text-align: center; padding: 40px 0 20px 0;">
        <h2 style="font-family: 'Orbitron', sans-serif; font-size: 2.5rem; margin-bottom: 10px;">
            PRICING TIERS
        </h2>
        <p style="color: #94a3b8; font-size: 1.1rem;">Choose the power you need</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="glass-card" style="text-align: center; border-top: 4px solid #94a3b8;">
            <h3 style="font-size: 1.5rem; margin-bottom: 10px;">STARTER</h3>
            <div style="font-size: 2.5rem; font-weight: 700; margin: 20px 0;">$0</div>
            <p style="color: #94a3b8; margin-bottom: 20px;">For hobbyists & students</p>
            <ul style="text-align: left; list-style: none; padding: 0; margin-bottom: 30px;">
                <li style="margin-bottom: 8px;">✅ Standard Transcription</li>
                <li style="margin-bottom: 8px;">✅ 50 request / day</li>
                <li style="margin-bottom: 8px;">✅ 2 Concurrent Tasks</li>
                <li style="margin-bottom: 8px;">❌ Voice Cloning</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("GET STARTED", key="btn_starter", use_container_width=True):
            st.session_state.show_auth_modal = True

    with col2:
        st.markdown("""
        <div class="glass-card" style="text-align: center; border: 1px solid #6366f1; box-shadow: 0 0 20px rgba(99, 102, 241, 0.2); transform: scale(1.05);">
            <div style="background: linear-gradient(135deg, #6366f1, #ec4899); color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; position: absolute; top: -12px; left: 50%; transform: translateX(-50%);">MOST POPULAR</div>
            <h3 style="font-size: 1.5rem; margin-bottom: 10px; color: #818cf8;">PRO</h3>
            <div style="font-size: 2.5rem; font-weight: 700; margin: 20px 0;">$29</div>
            <p style="color: #94a3b8; margin-bottom: 20px;">For content creators</p>
            <ul style="text-align: left; list-style: none; padding: 0; margin-bottom: 30px;">
                <li style="margin-bottom: 8px;">✅ High-Fi Transcription (Diarization)</li>
                <li style="margin-bottom: 8px;">✅ Unlimited Requests</li>
                <li style="margin-bottom: 8px;">✅ 10 Concurrent Tasks</li>
                <li style="margin-bottom: 8px;">✅ Voice Cloning & Avatars</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("GO PRO", key="btn_pro", type="primary", use_container_width=True):
             st.session_state.show_auth_modal = True

    with col3:
        st.markdown("""
        <div class="glass-card" style="text-align: center; border-top: 4px solid #ec4899;">
            <h3 style="font-size: 1.5rem; margin-bottom: 10px;">ENTERPRISE</h3>
            <div style="font-size: 2.5rem; font-weight: 700; margin: 20px 0;">CUSTOM</div>
            <p style="color: #94a3b8; margin-bottom: 20px;">For large scale deployment</p>
            <ul style="text-align: left; list-style: none; padding: 0; margin-bottom: 30px;">
                <li style="margin-bottom: 8px;">✅ Dedicated GPU Cluster</li>
                <li style="margin-bottom: 8px;">✅ Custom Model Fine-tuning</li>
                <li style="margin-bottom: 8px;">✅ SSO & SLA Support</li>
                <li style="margin-bottom: 8px;">✅ On-Premise Option</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("CONTACT SALES", key="btn_ent", use_container_width=True):
             st.info("Contact us at sales@voiceforge.ai")


def render_auth_modal():
    """Render login/register modal logic"""
    if st.session_state.get("show_auth_modal", False):
        with st.container():
            st.markdown("---")
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown("<h3 style='text-align: center;'>🔐 Access VoiceForge Platform</h3>", unsafe_allow_html=True)
                tab_login, tab_register = st.tabs(["Login", "Create Account"])
                
                client = get_api_client(st.session_state.api_base_url)
                
                with tab_login:
                    with st.form("login_form"):
                        email = st.text_input("Email")
                        password = st.text_input("Password", type="password")
                        submitted = st.form_submit_button("Log In", use_container_width=True, type="primary")
                        
                        if submitted:
                            try:
                                with st.spinner("Authenticating..."):
                                    data = client.login(email, password)
                                    st.session_state.auth_token = data["access_token"]
                                    st.session_state.authenticated = True
                                    user_info = client.get_me()
                                    st.session_state.user = user_info
                                    st.session_state.show_auth_modal = False
                                    st.success("Login successful!")
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Login failed: {str(e)}")

                with tab_register:
                    with st.form("register_form"):
                        new_email = st.text_input("Email")
                        new_pass = st.text_input("Password", type="password")
                        full_name = st.text_input("Full Name")
                        submitted = st.form_submit_button("Sign Up", use_container_width=True, type="primary")
                        
                        if submitted:
                            try:
                                with st.spinner("Creating account..."):
                                    client.register(new_email, new_pass, full_name)
                                    st.success("Account created! Please log in.")
                            except Exception as e:
                                st.error(f"Registration failed: {str(e)}")
            st.markdown("---")


def render_home():
    """Render the home/dashboard page"""
    
    # Check Authentication
    if not st.session_state.get("authenticated", False):
        # --- LANDING PAGE VIEW ---
        
        # Hero Section (Existing)
        st.markdown("""
        <div style="text-align: center; padding: 60px 0;">
            <h1 style="font-family: 'Orbitron', sans-serif; font-size: 4rem; font-weight: 900; 
                       text-transform: uppercase; letter-spacing: 8px;
                       background: linear-gradient(135deg, #ff0033 0%, #ff6600 100%);
                       -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                       text-shadow: 0 0 50px rgba(255, 0, 51, 0.5);">
                VOICEFORGE
            </h1>
            <p style="font-family: 'Rajdhani', sans-serif; font-size: 1.2rem; 
                      color: #b0b0b0; text-transform: uppercase; letter-spacing: 4px; margin-top: 8px;">
                SPEECH AI PLATFORM // POWERED BY NEURAL NETWORKS
            </p>
            <div style="margin-top: 20px; display: flex; justify-content: center; gap: 20px;">
                <div class="status-processing">GPU ACCELERATED</div>
                <div class="status-processing" style="border-color: #00d4ff; color: #00d4ff; background: rgba(0, 212, 255, 0.1);">REAL-TIME</div>
            </div>
            <div style="margin-top: 40px;">
        """, unsafe_allow_html=True)
        
        col_cta1, col_cta2, col_cta3 = st.columns([1,1,1])
        with col_cta2:
             if st.button("🚀 LAUNCH PLATFORM", type="primary", use_container_width=True):
                 st.session_state.show_auth_modal = True
        
        st.markdown("</div></div>", unsafe_allow_html=True)

        render_auth_modal()

        # Features (Marketing View)
        render_features_preview()
        
        # New Sections
        st.divider()
        render_pricing()
        
    else:
        # --- DASHBOARD VIEW (Authenticated) ---
        user_name = st.session_state.user.get("full_name", "User")
        st.markdown(f"""
        <div style="padding: 20px 0;">
            <h1 style="font-family: 'Orbitron', sans-serif;">Welcome back, <span style="color: #6366f1;">{user_name}</span></h1>
            <p style="color: #94a3b8;">Ready to forge some voice content?</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("🎤 **Transcription**\n\nConvert audio to text with high accuracy.")
            if st.button("Go to Transcribe", use_container_width=True):
                st.switch_page("pages/1_🎤_Transcribe.py")
        
        with col2:
            st.success("🔊 **Synthesis**\n\nGenerate lifelike speech from text.")
            if st.button("Go to Synthesize", use_container_width=True):
                st.switch_page("pages/2_🔊_Synthesize.py")
                
        with col3:
            st.warning("👥 **Diarization**\n\nIdentify speakers in your recordings.")
            if st.button("Go to Diarize", use_container_width=True):
                st.switch_page("pages/4_👥_Diarize.py")
                
        # Recent Activity Placeholder
        st.subheader("🕑 Recent Activity")
        st.markdown("*No recent tasks found.*")


def render_features_preview():
    # ROG Gaming Style Features (Rest of the original hero items)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 3rem;">🎤</div>
            <h3>Speech to Text</h3>
            <p>Word-level timestamps & speaker detection.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 3rem;">🔊</div>
            <h3>Text to Speech</h3>
            <p>300+ neural voices with emotion control.</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
         st.markdown("""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 3rem;">🤟</div>
            <h3>Sign Language</h3>
            <p>Real-time recognition & avatar generation.</p>
        </div>
        """, unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables"""
    defaults = {
        "api_base_url": "http://localhost:8001",
        "current_transcript": None,
        "transcription_history": [],
        "selected_language": "en-US",
        "selected_voice": None,
        "tts_speed": 1.0,
        "tts_pitch": 0.0,
        "theme": "dark",
        "authenticated": False,  # AUTH STATE
        "auth_token": None,
        "user": {},
        "show_auth_modal": False
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def render_sidebar():
    """Render the sidebar with navigation and settings"""
    with st.sidebar:
        # Title
        st.markdown("""<h1 style='text-align: center; color: #ff0033;'>VOICEFORGE</h1>""", unsafe_allow_html=True)
        
        if st.session_state.get("authenticated", False):
            st.success(f"👤 {st.session_state.user.get('email')}")
            if st.button("Log Out", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.auth_token = None
                st.session_state.user = {}
                st.rerun()
        else:
             if st.button("🔐 Log In / Sign Up", type="primary", use_container_width=True):
                 st.session_state.show_auth_modal = True
        
        # Settings
        with st.expander("⚙️ Settings", expanded=False):
            st.text_input("API URL", value=st.session_state.api_base_url, key="api_url_input")
            # Theme selector - Premium themes
            current_theme = st.session_state.get("theme", "dark")
            theme_options = {
                "🌙 Dark": "dark",
                "☀️ Light": "light"
            }
            theme_labels = list(theme_options.keys())
            theme_values = list(theme_options.values())
            
            try:
                current_index = theme_values.index(current_theme)
            except ValueError:
                current_index = 0
            
            selected_theme = st.selectbox(
                "🎨 Theme",
                options=theme_labels,
                index=current_index,
                help="Choose between premium dark and light themes"
            )
            
            new_theme = theme_options[selected_theme]
            if new_theme != current_theme:
                st.session_state.theme = new_theme
                st.rerun()

# Main app
def main():
    """Main application entry point"""
    load_css()
    init_session_state()
    render_sidebar()
    render_home()


if __name__ == "__main__":
    main()
