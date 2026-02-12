import streamlit as st
from typing import List, Dict, Any, Callable

class RTLAwareComponents:
    """UI components that adapt to RTL languages automatically"""

    def __init__(self, is_rtl: bool = False):
        self.is_rtl = is_rtl
        self.direction = "rtl" if is_rtl else "ltr"
        self.text_align = "right" if is_rtl else "left"

    def apply_global_styles(self):
        """Inject CSS for RTL support"""
        if self.is_rtl:
            st.markdown("""
            <style>
            .main .block-container {
                direction: rtl;
                text-align: right;
            }
            div[data-testid="stTextInput"] input {
                direction: rtl;
                text-align: right;
            }
            div[data-testid="stTextArea"] textarea {
                direction: rtl;
                text-align: right;
            }
            .stButton > button {
                direction: rtl;
            }
            /* Adjust sidebar for RTL if needed, though Streamlit usually handles it */
            [data-testid="stSidebar"] {
                direction: ltr; /* Keep sidebar UI ltr usually for better UX */
            }
            </style>
            """, unsafe_allow_html=True)

    def render_row(self, columns_content: List[Callable]):
        """Render a row of columns, reversed if RTL"""
        cols = st.columns(len(columns_content))

        display_order = range(len(columns_content))
        if self.is_rtl:
            display_order = reversed(display_order)

        for i, idx in enumerate(display_order):
            with cols[i]:
                columns_content[idx]()

    def transcript_segment(self, speaker: str, text: str, timestamp: str):
        """Render a transcript segment with RTL support"""
        align = "right" if self.is_rtl else "left"
        direction = "rtl" if self.is_rtl else "ltr"

        st.markdown(f"""
        <div style="direction: {direction}; text-align: {align}; margin-bottom: 15px; padding: 10px;
                    background: rgba(255,255,255,0.05); border-radius: 8px; border-left: 4px solid #6366f1;">
            <div style="font-weight: bold; color: #818cf8; margin-bottom: 4px;">
                {speaker} <span style="font-size: 0.8rem; font-weight: normal; color: #94a3b8;">({timestamp})</span>
            </div>
            <div style="color: #f8fafc; line-height: 1.5;">{text}</div>
        </div>
        """, unsafe_allow_html=True)

def get_rtl_components() -> RTLAwareComponents:
    # Determine RTL based on session state if available
    is_rtl = st.session_state.get("is_rtl", False)
    return RTLAwareComponents(is_rtl=is_rtl)
