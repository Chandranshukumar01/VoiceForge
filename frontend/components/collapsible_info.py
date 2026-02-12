import streamlit as st
from .lumina_theme import LuminaTheme, ThemeMode

class CollapsibleInfo:
    """
    "Click for more info" - hides complexity until needed
    Accessible, animated, non-intrusive
    """

    def __init__(self, theme_mode: str = "Dark"):
        mode = ThemeMode.LIGHT if theme_mode == "Light" else ThemeMode.DARK
        self.theme = LuminaTheme.get_theme(mode)

    def render(
        self,
        title: str,
        summary: str,
        details: str,
        icon: str = "ℹ️",
        default_open: bool = False
    ):
        """Collapsible panel with smooth animation"""

        # Unique key for this instance
        key = f"collapsible_{hash(title)}"

        # Initialize state
        if key not in st.session_state:
            st.session_state[key] = default_open

        is_open = st.session_state[key]

        css = f"""
        <style>
        .collapsible-container {{
            border: 1px solid {self.theme.bg_glass_border};
            border-radius: 12px;
            overflow: hidden;
            margin: 12px 0;
            background: {self.theme.bg_secondary};
        }}
        .collapsible-header {{
            padding: 16px 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: {self.theme.bg_glass};
            transition: background 0.2s;
        }}
        .collapsible-header:hover {{
            background: {self.theme.ai_suggestion}10;
        }}
        .collapsible-title {{
            display: flex;
            align-items: center;
            gap: 12px;
            color: {self.theme.text_primary};
            font-weight: 500;
        }}
        .collapsible-content {{
            max-height: {'1000px' if is_open else '0'};
            overflow: hidden;
            transition: max-height 0.3s ease, padding 0.3s ease;
            padding: {'20px' if is_open else '0 20px'};
            color: {self.theme.text_secondary};
            line-height: 1.6;
        }}
        </style>
        """

        st.markdown(css, unsafe_allow_html=True)

        # Header (clickable)
        st.markdown(f"""
        <div class="collapsible-container">
            <div class="collapsible-header">
                <div class="collapsible-title">
                    <span>{icon}</span>
                    <span>{title}</span>
                </div>
                <span>{'▲' if is_open else '▼'}</span>
            </div>
            <div class="collapsible-content">
                <p><strong>{summary}</strong></p>
                {details}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Toggle Info", key=f"btn_{key}"):
            st.session_state[key] = not is_open
            st.rerun()
