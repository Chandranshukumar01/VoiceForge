from typing import List
from sqlalchemy.orm import Session
from app.models.transcript import Transcript
from app.repositories.base import BaseRepository

class TranscriptRepository(BaseRepository[Transcript]):
    def search_by_vector(self, db: Session, embedding: List[float], limit: int = 5) -> List[Transcript]:
        """Semantic search using pgvector cosine similarity"""
        return db.query(Transcript).order_by(
            Transcript.embedding.cosine_distance(embedding)
        ).limit(limit).all()

    def get_by_user(self, db: Session, user_id: str, skip: int = 0, limit: int = 10) -> List[Transcript]:
        return db.query(Transcript).filter(Transcript.user_id == user_id).offset(skip).limit(limit).all()

transcript_repo = TranscriptRepository(Transcript)
