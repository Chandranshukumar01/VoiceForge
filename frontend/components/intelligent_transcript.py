import streamlit as st
from typing import List, Dict
import json
from .lumina_theme import LuminaTheme, ThemeMode

class IntelligentTranscript:
    """
    Interactive transcript with hover-to-reveal suggestions
    Never forces corrections, only offers help
    """

    def __init__(self, theme_mode: str = "Dark"):
        mode = ThemeMode.LIGHT if theme_mode == "Light" else ThemeMode.DARK
        self.theme = LuminaTheme.get_theme(mode)

    def render_word(
        self,
        word: str,
        confidence: float,
        alternatives: List[Dict],
        timestamp: float,
        has_visual_cue: bool = False
    ) -> str:
        """Render a single word with intelligence indicators"""

        # Determine styling based on confidence
        if confidence > 0.9:
            confidence_class = "word-certain"
            indicator = ""
        elif confidence > 0.7:
            confidence_class = "word-uncertain"
            indicator = "•"
        else:
            confidence_class = "word-low-conf"
            indicator = "◦"

        # Visual cue indicator (lip reading hint available)
        visual_icon = "👁️" if has_visual_cue else ""

        word_html = f"""
        <span class="word-wrapper {confidence_class}"
              data-word="{word}"
              data-confidence="{confidence}"
              data-alternatives='{json.dumps(alternatives)}'
              onclick="showWordOptions(this)">
            {word}{indicator}{visual_icon}
        </span>
        """
        return word_html

    def render_transcript(self, segments: List[Dict]):
        """Full interactive transcript"""

        css = f"""
        <style>
        .transcript-container {{
            font-family: 'Inter', system-ui, sans-serif;
            line-height: 2;
            padding: 20px;
            background: {self.theme.bg_secondary};
            border-radius: 16px;
            max-height: 600px;
            overflow-y: auto;
        }}
        .word-wrapper {{
            display: inline-block;
            padding: 2px 4px;
            margin: 0 1px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.2s ease;
            position: relative;
        }}
        .word-certain {{
            color: {self.theme.text_primary};
        }}
        .word-uncertain {{
            color: {self.theme.text_secondary};
            background: {self.theme.ai_confidence_medium}15;
            border-bottom: 2px dotted {self.theme.ai_confidence_medium};
        }}
        .word-low-conf {{
            color: {self.theme.text_muted};
            background: {self.theme.ai_confidence_low}15;
            border-bottom: 2px dotted {self.theme.ai_confidence_low};
        }}
        .word-wrapper:hover {{
            background: {self.theme.ai_suggestion}25;
            transform: scale(1.05);
        }}
        </style>

        <script>
        function showWordOptions(element) {{
            const alternatives = JSON.parse(element.dataset.alternatives);
            if (alternatives.length > 0) {{
                alert("AI Suggestions: " + alternatives.map(a => a.text + " (" + a.source + ")").join(", "));
            }}
        }}
        </script>
        """

        st.markdown(css, unsafe_allow_html=True)

        # Build transcript HTML
        html_parts = ['<div class="transcript-container">']

        for segment in segments:
            # Speaker label with emotion
            speaker_html = f"""
            <div style="margin: 16px 0 8px 0; color: {self.theme.accent_primary};
                        font-weight: 600; font-size: 0.875rem;">
                {segment['speaker']}
                <span style="color: {self.theme.text_muted}; font-weight: 400;">
                    {segment['emotion']} • {segment['start_time']}s
                </span>
            </div>
            """
            html_parts.append(speaker_html)

            # Words
            words_html = []
            for word in segment['words']:
                words_html.append(self.render_word(
                    word=word['text'],
                    confidence=word['confidence'],
                    alternatives=word.get('alternatives', []),
                    timestamp=word.get('timestamp', 0.0),
                    has_visual_cue=word.get('has_visual_cue', False)
                ))

            html_parts.append(' '.join(words_html))

        html_parts.append('</div>')
        st.markdown(''.join(html_parts), unsafe_allow_html=True)
