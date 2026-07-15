from __future__ import annotations

import hashlib
import math
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, Sequence

from dotenv import load_dotenv

load_dotenv()


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
HASH_FILE = BASE_DIR / ".file_hashes.json"
PIPELINE_VERSION = 2


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


@dataclass(frozen=True)
class ProjectSettings:
    pgvector_connection_string: str
    collection_name: str
    embedding_provider: str
    embedding_model: str
    llm_model: str
    chunk_size: int
    chunk_overlap: int
    hashing_features: int
    max_chunks_per_source: int

    @classmethod
    def from_env(cls) -> "ProjectSettings":
        return cls(
            pgvector_connection_string=os.getenv(
                "PGVECTOR_CONNECTION_STRING",
                "postgresql://raguser:ragpassword@localhost:5433/ragdb",
            ),
            collection_name=os.getenv("COLLECTION_NAME", "prompt_engineering_kb"),
            embedding_provider=os.getenv("EMBEDDING_PROVIDER", "hashing").strip().lower(),
            embedding_model=os.getenv(
                "EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2"
            ).strip(),
            llm_model=os.getenv("LLM_MODEL", "gemini-2.5-flash").strip(),
            chunk_size=int(os.getenv("CHUNK_SIZE", "700")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "120")),
            hashing_features=int(os.getenv("HASHING_FEATURES", "2048")),
            max_chunks_per_source=int(os.getenv("MAX_CHUNKS_PER_SOURCE", "2")),
        )

    def pipeline_fingerprint(self) -> dict[str, object]:
        return {
            "pipeline_version": PIPELINE_VERSION,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "embedding_provider_requested": self.embedding_provider,
            "embedding_model_requested": self.embedding_model,
            "hashing_features": self.hashing_features,
            "collection_name": self.collection_name,
        }


class Embedder(Protocol):
    provider_name: str
    model_name: str
    backend_description: str

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        ...


class HashingEmbedder:
    provider_name = "hashing"

    def __init__(self, *, n_features: int) -> None:
        self.model_name = f"hashing-charwb-{n_features}"
        self.backend_description = "pure-Python character n-gram hashing fallback"
        self._n_features = n_features

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        return [self._encode_one(text) for text in texts]

    def _encode_one(self, text: str) -> list[float]:
        normalized = re.sub(r"\s+", " ", text.lower()).strip()
        if not normalized:
            return [0.0] * self._n_features

        padded = f" {normalized} "
        vector = [0.0] * self._n_features
        for ngram_size in (3, 4, 5):
            if len(padded) < ngram_size:
                continue
            for index in range(len(padded) - ngram_size + 1):
                ngram = padded[index : index + ngram_size]
                bucket = int(hashlib.sha1(ngram.encode("utf-8")).hexdigest(), 16)
                vector[bucket % self._n_features] += 1.0

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class SentenceTransformerEmbedder:
    provider_name = "sentence-transformers"

    def __init__(self, model_name: str) -> None:
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self.backend_description = "sentence-transformers semantic embeddings"
        self._model = SentenceTransformer(model_name)

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = self._model.encode(
            list(texts),
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return vectors.tolist()


def build_embedder(
    settings: ProjectSettings,
    *,
    provider_override: str | None = None,
    model_override: str | None = None,
    strict: bool = False,
) -> tuple[Embedder, list[str]]:
    requested_provider = (provider_override or settings.embedding_provider).strip().lower()
    requested_model = (model_override or settings.embedding_model).strip()
    notes: list[str] = []

    if requested_provider in {"auto", "sentence-transformers"}:
        try:
            return SentenceTransformerEmbedder(requested_model), notes
        except Exception as exc:  # pragma: no cover - depends on runtime environment
            if requested_provider == "sentence-transformers" and strict:
                raise RuntimeError(
                    "Failed to initialize sentence-transformers embeddings. "
                    "Set EMBEDDING_PROVIDER=hashing for a no-torch fallback."
                ) from exc
            notes.append(
                "sentence-transformers initialization failed; using hashing fallback "
                f"instead ({exc.__class__.__name__}: {exc})"
            )

    if requested_provider in {"auto", "hashing", "sentence-transformers"}:
        return HashingEmbedder(n_features=settings.hashing_features), notes

    raise ValueError(
        "Unsupported EMBEDDING_PROVIDER. Use auto, sentence-transformers, or hashing."
    )


@dataclass(frozen=True)
class SearchHit:
    doc_id: str
    text: str
    source: str
    chunk_index: int
    total_chunks: int
    distance: float
    raw_format: str

    @property
    def similarity(self) -> float:
        return max(0.0, 1.0 - self.distance)


def choose_embedder_from_collection(
    settings: ProjectSettings, collection_metadata: dict | None
) -> tuple[Embedder, list[str]]:
    metadata = collection_metadata or {}
    provider = str(
        metadata.get("embedding_provider_actual", settings.embedding_provider)
    ).lower()
    model = str(metadata.get("embedding_model_actual", settings.embedding_model))
    return build_embedder(
        settings,
        provider_override=provider,
        model_override=model,
        strict=(provider == "sentence-transformers"),
    )


def diversify_hits(hits: list[SearchHit], *, top_k: int, max_per_source: int) -> list[SearchHit]:
    selected: list[SearchHit] = []
    per_source: dict[str, int] = {}

    for hit in hits:
        if len(selected) >= top_k:
            break
        used = per_source.get(hit.source, 0)
        if used >= max_per_source:
            continue
        selected.append(hit)
        per_source[hit.source] = used + 1

    seen_ids = {hit.doc_id for hit in selected}
    seen_sources = {hit.source for hit in selected}

    if len(selected) < top_k:
        for hit in hits:
            if len(selected) >= top_k:
                break
            if hit.doc_id in seen_ids:
                continue
            if hit.source in seen_sources:
                continue
            selected.append(hit)
            seen_ids.add(hit.doc_id)
            seen_sources.add(hit.source)

    if len(selected) < top_k:
        for hit in hits:
            if len(selected) >= top_k:
                break
            if hit.doc_id in seen_ids:
                continue
            selected.append(hit)
            seen_ids.add(hit.doc_id)

    return selected
