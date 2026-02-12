import streamlit as st
from .lumina_theme import LuminaTheme, ThemeMode

class InteractiveOnboarding:
    """
    Guided tour for first-time users
    Non-intrusive, dismissible, educational
    """

    def __init__(self, theme_mode: str = "Dark"):
        mode = ThemeMode.LIGHT if theme_mode == "Light" else ThemeMode.DARK
        self.theme = LuminaTheme.get_theme(mode)
        self.steps = [
            {
                'title': 'Welcome to VoiceForge',
                'content': 'Your AI-powered voice assistant. Everything happens locally—your data never leaves your device.',
                'action': 'Get Started'
            },
            {
                'title': 'The Living Transcript',
                'content': 'Words with dots (•) have alternatives. Hover to see AI suggestions from lip reading and context.',
                'action': 'Try It'
            },
            {
                'title': 'Gentle Corrections',
                'content': 'Never forced. Click any word to see options. The AI learns from your choices to improve for everyone.',
                'action': 'Understood'
            },
            {
                'title': 'Collective Intelligence',
                'content': 'Your corrections help the global model—privately. Federated learning means privacy-preserving improvement.',
                'action': 'Start Using VoiceForge'
            }
        ]

    def render(self):
        """Show onboarding if first visit"""
        if 'onboarding_complete' not in st.session_state:
            st.session_state.onboarding_complete = False
            st.session_state.onboarding_step = 0

        if st.session_state.onboarding_complete:
            return

        current_step = st.session_state.onboarding_step
        step = self.steps[current_step]

        # Progress dots
        progress_html = '<div style="display: flex; gap: 8px; justify-content: center; margin: 24px 0;">'
        for i in range(len(self.steps)):
            bg = self.theme.accent_primary if i == current_step else self.theme.text_muted
            width = "24px" if i == current_step else "8px"
            radius = "4px" if i == current_step else "50%"
            progress_html += f'<div style="width: {width}; height: 8px; border-radius: {radius}; background: {bg}; transition: all 0.3s;"></div>'
        progress_html += '</div>'

        # Modal overlay
        st.markdown(f"""
        <style>
        .onboarding-overlay {{
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.75);
            backdrop-filter: blur(8px);
            z-index: 9999;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .onboarding-card {{
            background: {self.theme.bg_glass};
            backdrop-filter: blur(20px);
            border: 1px solid {self.theme.bg_glass_border};
            border-radius: 24px;
            padding: 40px;
            max-width: 480px;
            text-align: center;
            box-shadow: 0 25px 50px -12px rgba(0,0,0,0.5);
        }}
        </style>
        <div class="onboarding-overlay">
            <div class="onboarding-card">
                <h2 style="color: {self.theme.text_primary}; margin-bottom: 16px;">{step['title']}</h2>
                <p style="color: {self.theme.text_secondary}; line-height: 1.6; margin-bottom: 24px;">{step['content']}</p>
                {progress_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

        cols = st.columns([1, 1, 1])
        with cols[1]:
            if st.button(step['action'], type="primary", use_container_width=True, key="onboarding_next"):
                if current_step < len(self.steps) - 1:
                    st.session_state.onboarding_step += 1
                else:
                    st.session_state.onboarding_complete = True
                st.rerun()
            if st.button("Skip Tour", use_container_width=True, key="onboarding_skip"):
                st.session_state.onboarding_complete = True
                st.rerun()
