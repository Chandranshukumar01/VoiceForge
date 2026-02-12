import streamlit as st
from typing import Optional, Callable
from .lumina_theme import LuminaTheme, ThemeMode

class GlassCard:
    """Glassmorphism card with neumorphic depth"""

    def __init__(
        self,
        title: str,
        subtitle: Optional[str] = None,
        icon: Optional[str] = None,
        theme_mode: str = "Dark",
        blur: int = 12,
        opacity: float = 0.7,
        hover_effect: bool = True
    ):
        mode = ThemeMode.LIGHT if theme_mode == "Light" else ThemeMode.DARK
        self.theme = LuminaTheme.get_theme(mode)
        self.title = title
        self.subtitle = subtitle
        self.icon = icon
        self.blur = blur
        self.opacity = opacity
        self.hover_effect = hover_effect

    def __enter__(self):
        glass_css = f"""
        <style>
        .glass-card {{
            background: {self.theme.bg_glass};
            backdrop-filter: blur({self.blur}px);
            -webkit-backdrop-filter: blur({self.blur}px);
            border: 1px solid {self.theme.bg_glass_border};
            border-radius: 24px;
            padding: 24px;
            box-shadow:
                8px 8px 16px {self.theme.shadow_dark},
                -8px -8px 16px {self.theme.shadow_light};
            transition: all 0.3s ease;
            margin-bottom: 20px;
        }}
        .glass-card:hover {{
            transform: translateY(-2px);
            box-shadow:
                12px 12px 24px {self.theme.shadow_dark},
                -12px -12px 24px {self.theme.shadow_light};
        }}
        .glass-title {{
            color: {self.theme.text_primary};
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .glass-subtitle {{
            color: {self.theme.text_secondary};
            font-size: 0.875rem;
            margin-bottom: 16px;
        }}
        </style>
        """
        st.markdown(glass_css, unsafe_allow_html=True)
        st.markdown(f'<div class="glass-card">', unsafe_allow_html=True)

        # Header
        icon_html = f'<span>{self.icon}</span>' if self.icon else ''
        title_html = f'<div class="glass-title">{icon_html}{self.title}</div>'
        st.markdown(title_html, unsafe_allow_html=True)

        if self.subtitle:
            st.markdown(f'<div class="glass-subtitle">{self.subtitle}</div>',
                      unsafe_allow_html=True)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        st.markdown('</div>', unsafe_allow_html=True)
