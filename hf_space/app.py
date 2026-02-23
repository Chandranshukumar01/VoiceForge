"""
Hugging Face Spaces Demo App for VoiceForge
Lightweight demo showing TTS and basic STT on CPU tier
"""

import gradio as gr
import os
import sys
import time
from pathlib import Path

# Add backend to path if not already available
# In HF Spaces, the 'app' folder (from backend/app) is copied to the root
if not (Path(__file__).parent / "app").exists():
    sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
else:
    sys.path.insert(0, str(Path(__file__).parent))

from app.core.tier_config import get_current_config, get_tier_info

# Detect tier on startup
config = get_current_config()
tier_info = get_tier_info()

print(f"🎯 VoiceForge Demo - Tier: {config.name}")
print(f"📊 Resources: {tier_info['resources']}")
print(f"✅ Features enabled: {[k for k,v in tier_info['features'].items() if v]}")


# Import services based on tier
services = {}

if config.tts_enabled:
    try:
        from app.services.tts_service import TTSService
        services['tts'] = TTSService()
        print("✅ TTS loaded")
    except Exception as e:
        print(f"⚠️ TTS failed to load: {e}")
        services['tts'] = None

if config.stt_enabled:
    try:
        from app.services.stt_service import STTService
        services['stt'] = STTService()
        print(f"✅ STT loaded ({config.stt_model.name})")
    except Exception as e:
        print(f"⚠️ STT failed to load: {e}")
        services['stt'] = None


# Demo functions
async def text_to_speech(text, voice="af_bella"):
    """Convert text to speech"""
    if not services.get('tts'):
        return None, "TTS not available in this tier"
    
    try:
        start_time = time.time()
        result = await services['tts'].synthesize(text, voice=voice)
        # Save base64 audio content to temporary file
        import base64
        import tempfile
        audio_content = base64.b64decode(result['audio_content'])
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_content)
            temp_path = f.name
        proc_time = time.time() - start_time
        return temp_path, f"✅ Generated in {proc_time:.2f}s (CPU)"
    except Exception as e:
        return None, f"❌ Error: {str(e)}"


async def speech_to_text(audio_file):
    """Convert speech to text"""
    if not services.get('stt'):
        return "STT not available in this tier", ""
    
    try:
        start_time = time.time()
        result = await services['stt'].transcribe(audio_file)
        text = result.get('text', '')
        lang = result.get('language', 'unknown')
        proc_time = time.time() - start_time
        return text, f"Language: {lang} | Time: {proc_time:.2f}s"
    except Exception as e:
        return f"❌ Error: {str(e)}", ""


def get_status():
    """Get current tier and resource information"""
    info = get_tier_info()
    
    status_text = f"""
🎯 **Deployment Tier: {info['name']}**

📊 **Resources Detected:**
• RAM: {info['resources']['ram_gb']} GB
• CPU: {info['resources']['cpu_count']} cores
• GPU: {'✅ Yes' if info['resources']['gpu_available'] else '❌ No'}
{('• GPU Memory: ' + str(info['resources']['gpu_memory_gb']) + ' GB') if info['resources']['gpu_available'] else ''}

✅ **Available Features:**
{chr(10).join(['• ' + k.replace('_', ' ').title() for k,v in info['features'].items() if v]) or 'None enabled'}

❌ **Disabled Features:**
{chr(10).join(['• ' + k.replace('_', ' ').title() for k,v in info['features'].items() if not v]) or 'All features enabled'}

💡 **For full functionality with all features:**
👉 Install locally with GPU: See [Local Installation Guide](https://github.com/Chandranshukumar01/VoiceForge#local-installation)
"""
    return status_text

# Warm up TTS with a short phrase to reduce first-request latency
if services.get('tts'):
    import asyncio
    try:
        asyncio.get_event_loop().run_until_complete(
            services['tts'].synthesize("Hello", voice="af_bella")
        )
        print("✅ TTS warmed up")
    except Exception as e:
        print(f"⚠️ TTS warm-up failed (will warm on first request): {e}")

# Dark theme matching VoiceForge Pro
VOICEFORGE_THEME = gr.themes.Soft(
    primary_hue="cyan",
    secondary_hue="blue",
    neutral_hue="slate",
).set(
    body_background_fill="*neutral_950",
    body_background_fill_dark="*neutral_950",
    background_fill_primary="*neutral_900",
    background_fill_primary_dark="*neutral_900",
    background_fill_secondary="*neutral_800",
    background_fill_secondary_dark="*neutral_800",
    button_primary_background_fill="*primary_600",
    button_primary_background_fill_dark="*primary_600",
    button_primary_text_color="white",
    button_secondary_background_fill="*neutral_700",
    button_secondary_background_fill_dark="*neutral_700",
    border_color_accent="*primary_500",
    border_color_accent_dark="*primary_500",
    body_text_color="*neutral_100",
    body_text_color_dark="*neutral_100",
    block_title_text_color="*neutral_100",
    block_title_text_color_dark="*neutral_100",
)

VOICEFORGE_CSS = """
    .gradio-container {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important;
    }
    .tabitem {
        background: rgba(30, 41, 59, 0.8) !important;
        border: 1px solid rgba(0, 240, 255, 0.2) !important;
        border-radius: 12px !important;
    }
    button.primary {
        background: linear-gradient(135deg, #0891b2 0%, #0e7490 100%) !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(8, 145, 178, 0.3) !important;
    }
    button.primary:hover {
        box-shadow: 0 6px 20px rgba(8, 145, 178, 0.5) !important;
        transform: translateY(-1px);
    }
"""

# Build Gradio interface
def create_demo():
    with gr.Blocks(title="VoiceForge Demo") as demo:
        gr.Markdown("""
<div align="center">

# 🎭 VoiceForge Demo
### AI-Powered Speech & Voice Platform

<div style="background: rgba(0,240,255,0.1); border: 1px solid rgba(0,240,255,0.3); border-radius: 12px; padding: 16px; margin: 16px 0;">
⚠️ <strong>Running on Hugging Face Spaces (Free CPU Tier)</strong><br>
This is a limited demo. For full performance, install locally with GPU.
</div>

</div>
        """)
        
        # Status Section
        with gr.Row():
            with gr.Column():
                status_btn = gr.Button("📊 Check System Status", variant="secondary")
                status_output = gr.Markdown()
                status_btn.click(get_status, outputs=status_output)
        
        # Main features
        with gr.Tabs():
            # TTS Tab
            with gr.Tab("🗣️ Text to Speech"):
                if config.tts_enabled:
                    gr.Markdown(f"✅ **Enabled** - Model: {config.tts_model}")
                    
                    with gr.Row():
                        with gr.Column():
                            text_input = gr.Textbox(
                                label="Enter text to speak",
                                placeholder="Hello, this is VoiceForge speaking...",
                                lines=3
                            )
                            voice_select = gr.Dropdown(
                                choices=["af_bella", "af_sarah", "am_adam", "am_michael"],
                                value="af_bella",
                                label="Voice"
                            )
                            tts_btn = gr.Button("🔊 Generate Speech", variant="primary")
                        
                        with gr.Column():
                            audio_output = gr.Audio(label="Generated Speech")
                            tts_status = gr.Textbox(label="Status", interactive=False)
                    
                    tts_btn.click(
                        text_to_speech,
                        inputs=[text_input, voice_select],
                        outputs=[audio_output, tts_status],
                        api_name="synthesize"
                    )
                else:
                    gr.Markdown("❌ **Text-to-Speech disabled** in current tier")
            
            # STT Tab
            with gr.Tab("🎙️ Speech to Text"):
                if config.stt_enabled:
                    gr.Markdown(f"✅ **Enabled** - Model: {config.stt_model.name} ({config.stt_model.description})")
                    
                    with gr.Row():
                        with gr.Column():
                            audio_input = gr.Audio(
                                label="Upload or Record Audio",
                                sources=["microphone", "upload"],
                                type="filepath"
                            )
                            stt_btn = gr.Button("📝 Transcribe", variant="primary")
                        
                        with gr.Column():
                            text_output = gr.Textbox(
                                label="Transcription",
                                lines=5
                            )
                            lang_output = gr.Textbox(label="Language Detection", interactive=False)
                    
                    stt_btn.click(
                        speech_to_text,
                        inputs=audio_input,
                        outputs=[text_output, lang_output],
                        api_name="transcribe"
                    )
                    
                    if not config.real_time_stt:
                        gr.Markdown("⚠️ **Note:** Real-time transcription disabled. Upload complete files only.")
                else:
                    gr.Markdown("❌ **Speech-to-Text disabled** in current tier")
            
            # Disabled features info
            disabled_features = [k for k,v in tier_info['features'].items() if not v]
            if disabled_features:
                with gr.Tab("❌ Disabled Features"):
                    gr.Markdown(f"""
The following features are **not available** in this demo due to resource constraints:

{chr(10).join(['• **' + f.replace("_", " ").title() + '**' for f in disabled_features])}

**Why?** These features require:
• More RAM (16GB+)
• GPU acceleration
• Higher compute resources

💡 **Want these features?**
👉 [Install VoiceForge locally](https://github.com/Chandranshukumar01/VoiceForge#local-installation)
                    """)
        
        # Footer
        gr.Markdown("""
---
🔗 **GitHub**: [Chandranshukumar01/VoiceForge](https://github.com/Chandranshukumar01/VoiceForge)  
⭐ Star us if you find this useful!
        """)
    
    return demo


if __name__ == "__main__":
    demo = create_demo()
    demo.launch(server_name="0.0.0.0", server_port=7860, theme=VOICEFORGE_THEME, css=VOICEFORGE_CSS)
