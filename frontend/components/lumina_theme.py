from enum import Enum
from dataclasses import dataclass

class ThemeMode(Enum):
    DARK = "dark"
    LIGHT = "light"
    SYSTEM = "system"
    DYNAMIC = "dynamic"

@dataclass
class ColorPalette:
    bg_primary: str
    bg_secondary: str
    bg_glass: str
    bg_glass_border: str
    shadow_light: str
    shadow_dark: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent_primary: str
    accent_secondary: str
    accent_success: str
    accent_warning: str
    accent_error: str
    ai_suggestion: str
    ai_confidence_high: str
    ai_confidence_medium: str
    ai_confidence_low: str

class LuminaTheme:
    THEMES = {
        ThemeMode.DARK: ColorPalette(
            bg_primary="#0f172a",
            bg_secondary="#1e293b",
            bg_glass="rgba(30, 41, 59, 0.7)",
            bg_glass_border="rgba(255, 255, 255, 0.1)",
            shadow_light="rgba(255, 255, 255, 0.05)",
            shadow_dark="rgba(0, 0, 0, 0.5)",
            text_primary="#f8fafc",
            text_secondary="#cbd5e1",
            text_muted="#64748b",
            accent_primary="#38bdf8",
            accent_secondary="#818cf8",
            accent_success="#34d399",
            accent_warning="#fbbf24",
            accent_error="#f87171",
            ai_suggestion="#a78bfa",
            ai_confidence_high="#34d399",
            ai_confidence_medium="#fbbf24",
            ai_confidence_low="#f87171"
        ),
        ThemeMode.LIGHT: ColorPalette(
            bg_primary="#f8fafc",
            bg_secondary="#f1f5f9",
            bg_glass="rgba(255, 255, 255, 0.7)",
            bg_glass_border="rgba(0, 0, 0, 0.05)",
            shadow_light="rgba(255, 255, 255, 0.8)",
            shadow_dark="rgba(0, 0, 0, 0.1)",
            text_primary="#0f172a",
            text_secondary="#475569",
            text_muted="#94a3b8",
            accent_primary="#0284c7",
            accent_secondary="#4f46e5",
            accent_success="#059669",
            accent_warning="#d97706",
            accent_error="#dc2626",
            ai_suggestion="#7c3aed",
            ai_confidence_high="#059669",
            ai_confidence_medium="#d97706",
            ai_confidence_low="#dc2626"
        )
    }

    @classmethod
    def get_theme(cls, mode: ThemeMode) -> ColorPalette:
        # Simplification: fallback to DARK if not LIGHT
        if mode == ThemeMode.LIGHT:
            return cls.THEMES[ThemeMode.LIGHT]
        return cls.THEMES[ThemeMode.DARK]
