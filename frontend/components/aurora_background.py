import streamlit as st
from .lumina_theme import LuminaTheme, ThemeMode

class AuroraBackground:
    """
    Animated aurora gradient background
    Creates calming, organic visual interest
    """

    def __init__(self, theme_mode: str = "Dark"):
        mode = ThemeMode.LIGHT if theme_mode == "Light" else ThemeMode.DARK
        self.theme = LuminaTheme.get_theme(mode)

    def render(self):
        """Inject animated aurora background"""

        colors = {
            'dark': ['#0f172a', '#1e1b4b', '#312e81', '#1e293b'],
            'light': ['#f0f9ff', '#e0f2fe', '#dbeafe', '#f8fafc']
        }

        # Check if the primary background color corresponds to light or dark
        is_dark = self.theme.bg_primary == "#0f172a"
        palette = colors['dark'] if is_dark else colors['light']

        css = f"""
        <style>
        .stApp {{
            background: {self.theme.bg_primary};
        }}
        .aurora-container {{
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            overflow: hidden;
            z-index: -1;
            pointer-events: none;
        }}
        .aurora-blob {{
            position: absolute;
            border-radius: 50%;
            filter: blur(80px);
            opacity: 0.4;
            animation: float 20s infinite ease-in-out;
        }}
        .blob-1 {{
            width: 600px; height: 600px;
            background: {palette[1]};
            top: -200px; left: -200px;
            animation-delay: 0s;
        }}
        .blob-2 {{
            width: 500px; height: 500px;
            background: {palette[2]};
            top: 50%; right: -150px;
            animation-delay: -5s;
        }}
        .blob-3 {{
            width: 400px; height: 400px;
            background: {palette[0]};
            bottom: -100px; left: 30%;
            animation-delay: -10s;
        }}
        @keyframes float {{
            0%, 100% {{ transform: translate(0, 0) scale(1); }}
            33% {{ transform: translate(30px, -50px) scale(1.1); }}
            66% {{ transform: translate(-20px, 20px) scale(0.9); }}
        }}
        </style>

        <div class="aurora-container">
            <div class="aurora-blob blob-1"></div>
            <div class="aurora-blob blob-2"></div>
            <div class="aurora-blob blob-3"></div>
        </div>
        """
        st.markdown(css, unsafe_allow_html=True)
