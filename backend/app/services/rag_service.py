"""
Voice-First RAG Service
Semantic search across meeting transcripts using pgvector
"""

import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
from app.repositories.transcript_repository import transcript_repo
from app.services.agent_service import get_agent_service

logger = logging.getLogger(__name__)

class VoiceRAGService:
    def __init__(self):
        self.encoder = None
        self.model_name = "BAAI/bge-small-en-v1.5"
        logger.info(f"🧠 VoiceRAG Service initialized (Lazy load enabled: {self.model_name})")

    def _load_encoder(self):
        if self.encoder is None:
            from sentence_transformers import SentenceTransformer
            logger.info(f"🔥 Loading SOTA RAG encoder: {self.model_name}")
            self.encoder = SentenceTransformer(self.model_name)
            logger.info("✅ RAG encoder loaded")

    async def query_transcripts(self, db: Session, query_text: str, user_id: str = None) -> Dict[str, Any]:
        """Search past transcripts and generate contextual response"""
        # 1. Lazy load
        self._load_encoder()
        
        # 2. Generate embedding
        query_vec = self.encoder.encode(query_text)
        query_embedding = query_vec.tolist() if hasattr(query_vec, 'tolist') else list(query_vec)

        # 2. Semantic search via pgvector (cosine similarity)
        results = transcript_repo.search_by_vector(db, query_embedding, limit=3)

        if not results:
            return {
                "answer": "I couldn't find any relevant information in your past transcripts.",
                "sources": [],
                "query": query_text
            }

        # 3. Build context for LLM
        context_parts = []
        for r in results:
            date_str = r.created_at.strftime("%Y-%m-%d")
            context_parts.append(f"Transcript from {date_str}:\n{r.text_content}")

        context = "\n---\n".join(context_parts)

        # 4. Generate answer via Agent
        agent = get_agent_service()
        prompt = f"""You are a meeting assistant. Use the following excerpts from past meetings to answer the user's question.
If the information is not in the excerpts, say you don't know.

Excerpts:
{context}

Question: {query_text}
"""

        full_answer = ""
        async for chunk in agent.chat(prompt):
            full_answer += chunk

        return {
            "answer": full_answer,
            "sources": [{"id": str(r.id), "date": r.created_at.isoformat()} for r in results],
            "query": query_text
        }

_rag_service = None

def get_rag_service() -> VoiceRAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = VoiceRAGService()
    return _rag_service
