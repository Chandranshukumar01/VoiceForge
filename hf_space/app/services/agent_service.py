"""
VoiceForge AI Agent (Jarvis Mode)
Powered by Pipecat + Ollama (Llama 3.2 3B) + Kokoro + Whisper
100% Free, Local-First
"""

import logging
from typing import AsyncGenerator, List, Dict, Any
import ollama
from app.core.config import get_settings
from app.core.adaptive import get_adaptive_manager

logger = logging.getLogger(__name__)

class VoiceForgeAgent:
    def __init__(self):
        self.settings = get_settings()
        self.adaptive = get_adaptive_manager()
        self.model = self.adaptive.get_llm_model_name()
        self.system_prompt = """You are VoiceForge Agent, a voice-first AI assistant.
Rules:
1. Keep responses under 2 sentences for natural voice interaction.
2. Be helpful, concise, and professional.
3. You have access to the user's past transcripts and can help summarize or search them.
4. If asked to perform an action, describe what you are doing."""
        logger.info(f"🤖 Agent initialized with LLM: {self.model}")

    async def chat(self, user_input: str, history: List[Dict[str, str]] = None) -> AsyncGenerator[str, None]:
        """Stream response from local Ollama LLM"""
        messages = [{"role": "system", "content": self.system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_input})

        try:
            client = ollama.AsyncClient(host=self.settings.ollama_base_url)
            # Ensure model is pulled
            # await client.pull(self.model)

            stream = await client.chat(
                model=self.model,
                messages=messages,
                stream=True
            )

            async for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']

        except Exception as e:
            logger.error(f"Ollama chat failed: {e}")
            yield f"I'm sorry, I'm having trouble connecting to my brain (Ollama at {self.settings.ollama_base_url}). Please ensure Ollama is running and model '{self.model}' is pulled."

    async def analyze_context(self, transcript: str, context: str = "") -> Dict[str, Any]:
        """Agent analyzes transcript and suggests actions"""
        client = ollama.AsyncClient(host=self.settings.ollama_base_url)
        prompt = f"Analyze this transcript and suggest 3 follow-up actions:\n{transcript}\nContext: {context}"

        response = await client.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return {"suggestions": response['message']['content'], "auto_execute": False}

_agent_service = None

def get_agent_service() -> VoiceForgeAgent:
    global _agent_service
    if _agent_service is None:
        _agent_service = VoiceForgeAgent()
    return _agent_service
