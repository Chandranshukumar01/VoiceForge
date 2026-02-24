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
        import asyncio
        import time

        messages = [{"role": "system", "content": self.system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_input})

        max_retries = 3
        timeout = 30 # seconds
        
        for attempt in range(max_retries):
            try:
                client = ollama.AsyncClient(host=self.settings.ollama_base_url)
                
                # Wrap the entire streaming response in a timeout
                # Note: streaming responses need more careful timeout handling
                # We'll use wait_for on the generator itself if possible, or chunk by chunk
                
                stream = await asyncio.wait_for(
                    client.chat(
                        model=self.model,
                        messages=messages,
                        stream=True
                    ),
                    timeout=timeout
                )

                async for chunk in stream:
                    if 'message' in chunk and 'content' in chunk['message']:
                        yield chunk['message']['content']
                
                return # Success, exit retry loop

            except (asyncio.TimeoutError, Exception) as e:
                logger.warning(f"⚠️ Ollama chat attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.info(f"🔄 Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"❌ All {max_retries} attempts failed for Ollama.")
                    yield f"I'm sorry, I'm having trouble connecting to my brain (Ollama). I tried {max_retries} times but timed out. Please ensure Ollama is running and model '{self.model}' is pulled."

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
