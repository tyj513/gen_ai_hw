from __future__ import annotations

import json
import re
from dataclasses import dataclass

import numpy as np
import psycopg2
import psycopg2.extras
from pgvector.psycopg2 import register_vector


@dataclass(frozen=True)
class StoredChunk:
    doc_id: str
    text: str
    embedding: list[float]
    metadata: dict[str, object]


class PgVectorStore:
    """PostgreSQL + pgvector vector store.

    Uses the cosine distance operator (<=>) for nearest-neighbour search
    and JSONB for chunk text, metadata, and collection-level settings.
    """

    def __init__(self, connection_string: str) -> None:
        self._conn = psycopg2.connect(connection_string)
        self._conn.autocommit = True
        self._init_db()
        register_vector(self._conn)

    def _init_db(self) -> None:
        with self._conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS collection_meta (
                    key TEXT PRIMARY KEY,
                    value JSONB NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    doc_id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    text TEXT NOT NULL,
                    metadata JSONB NOT NULL,
                    embedding vector
                )
                """
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks (source)"
            )

    # ── Public API ────────────────────────────────────────────────────

    def reset(self) -> None:
        with self._conn.cursor() as cur:
            cur.execute("DELETE FROM chunks")
            cur.execute("DELETE FROM collection_meta")

    def count(self) -> int:
        with self._conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM chunks")
            row = cur.fetchone()
            return int(row[0]) if row else 0

    def set_metadata(self, metadata: dict[str, object]) -> None:
        with self._conn.cursor() as cur:
            for key, value in metadata.items():
                cur.execute(
                    """
                    INSERT INTO collection_meta (key, value)
                    VALUES (%s, %s)
                    ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value
                    """,
                    (key, json.dumps(value, ensure_ascii=False)),
                )

    def get_metadata(self) -> dict[str, object]:
        with self._conn.cursor() as cur:
            cur.execute("SELECT key, value FROM collection_meta")
            return {row[0]: row[1] for row in cur.fetchall()}

    def delete_source(self, source: str) -> int:
        with self._conn.cursor() as cur:
            cur.execute("DELETE FROM chunks WHERE source = %s", (source,))
            return cur.rowcount

    def upsert_chunks(self, chunks: list[StoredChunk]) -> None:
        if not chunks:
            return

        doc_ids = [c.doc_id for c in chunks]
        with self._conn.cursor() as cur:
            cur.execute("DELETE FROM chunks WHERE doc_id = ANY(%s)", (doc_ids,))
            for c in chunks:
                vec = np.array(c.embedding, dtype=np.float32)
                norm = np.linalg.norm(vec)
                if norm > 0:
                    vec = vec / norm
                cur.execute(
                    """
                    INSERT INTO chunks (doc_id, source, text, metadata, embedding)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        c.doc_id,
                        str(c.metadata.get("source", "")),
                        c.text,
                        json.dumps(c.metadata, ensure_ascii=False),
                        vec,
                    ),
                )

    def list_metadatas(self) -> list[dict[str, object]]:
        with self._conn.cursor() as cur:
            cur.execute("SELECT metadata FROM chunks ORDER BY source")
            return [row[0] for row in cur.fetchall()]

    def _lexical_bonus(self, *, query_text: str, source: str, text: str) -> float:
        normalized = query_text.lower().strip()
        if not normalized:
            return 0.0

        haystack = f"{source} {text}".lower()
        stopwords = {"what", "is", "the", "a", "an", "of", "and", "to", "in", "for"}
        terms = {
            term
            for term in re.findall(r"[a-z0-9][a-z0-9\\-_+]{2,}", normalized)
            if term not in stopwords
        }
        if not terms:
            return 0.0

        matched = sum(1 for term in terms if term in haystack)
        bonus = 0.15 * (matched / len(terms))
        if normalized in haystack:
            bonus += 0.08
        return bonus

    def query(
        self, embedding: list[float], *, limit: int, query_text: str = ""
    ) -> list[dict[str, object]]:
        vec = np.array(embedding, dtype=np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm

        with self._conn.cursor() as cur:
            cur.execute(
                """
                SELECT doc_id, text, metadata,
                       1 - (embedding <=> %s) AS cosine_sim
                FROM chunks
                ORDER BY embedding <=> %s
                LIMIT %s
                """,
                (vec, vec, limit),
            )
            rows = cur.fetchall()

        items: list[dict[str, object]] = []
        for row in rows:
            doc_id, text, meta, cosine_sim = row
            bonus = self._lexical_bonus(
                query_text=query_text,
                source=str(meta.get("source", "")),
                text=text,
            )
            items.append(
                {
                    "doc_id": doc_id,
                    "text": text,
                    "metadata": meta,
                    "distance": 1.0 - cosine_sim - bonus,
                    "similarity": cosine_sim + bonus,
                }
            )

        items.sort(key=lambda x: x["distance"])
        return items[:limit]
