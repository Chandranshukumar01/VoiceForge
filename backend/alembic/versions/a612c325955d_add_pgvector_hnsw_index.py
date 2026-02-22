"""Add pgvector HNSW index

Revision ID: a612c325955d
Revises: 0770b08ee397
Create Date: 2026-02-19 23:59:59.651260

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a612c325955d'
down_revision: Union[str, Sequence[str], None] = '0770b08ee397'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Section 9.4: Add HNSW index for O(log N) vector search (PostgreSQL + pgvector only)."""
    conn = op.get_bind()
    if conn.dialect.name != "postgresql":
        return
    try:
        op.execute("""
            CREATE INDEX IF NOT EXISTS ix_transcripts_embedding_hnsw
            ON transcripts USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64);
        """)
    except Exception:
        pass  # Column may be float[] not vector - add vector migration first


def downgrade() -> None:
    """Remove HNSW index."""
    conn = op.get_bind()
    if conn.dialect.name != "postgresql":
        return
    try:
        op.execute("DROP INDEX IF EXISTS ix_transcripts_embedding_hnsw;")
    except Exception:
        pass
