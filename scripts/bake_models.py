"""
VoiceForge Model Baking Script
Pre-downloads critical ML models for deployment images (Hugging Face / Docker)
"""

import os
import sys
from pathlib import Path
from huggingface_hub import snapshot_download

# Define models to bake into the image
MODELS_TO_BAKE = [
    {
        "repo_id": "meta-llama/Prompt-Guard-86M",
        "local_dir": "models/prompt_guard",
        "description": "Prompt Injection Defense"
    },
    {
        "repo_id": "BAAI/bge-small-en-v1.5",
        "local_dir": "models/embeddings",
        "description": "Text Embeddings for Collective RAG"
    },
    {
        "repo_id": "hexgrad/Kokoro-82M",
        "local_dir": "models/tts",
        "description": "Default TTS weights"
    }
]

def bake_models():
    print("🥯 Starting Model Baking Process...")
    root = Path(__file__).parent.parent
    
    # Ensure models dir exists
    models_path = root / "models"
    models_path.mkdir(exist_ok=True)
    
    for model in MODELS_TO_BAKE:
        target_dir = root / model["local_dir"]
        print(f"📥 Downloading {model['description']} ({model['repo_id']}) to {model['local_dir']}...")
        
        try:
            snapshot_download(
                repo_id=model["repo_id"],
                local_dir=str(target_dir),
                local_dir_use_symlinks=False
            )
            print(f"✅ Successfully baked {model['repo_id']}")
        except Exception as e:
            print(f"❌ Failed to download {model['repo_id']}: {e}")
            # Don't fail the whole script, but log it
            
    print("🎉 Model Baking Complete!")

if __name__ == "__main__":
    bake_models()
