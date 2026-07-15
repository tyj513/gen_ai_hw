from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

# ── Parse CLI args before heavy imports so --help works without deps ─
_parser = argparse.ArgumentParser(
    description="Clean raw files, create processed text, and rebuild/update the local vector index.",
    epilog=(
        "Examples:\n"
        "  python data_update.py\n"
        "  python data_update.py --rebuild"
    ),
    formatter_class=argparse.RawDescriptionHelpFormatter,
)
_parser.add_argument(
    "--rebuild",
    action="store_true",
    help="Delete processed text and rebuild the full vector index from scratch.",
)
if __name__ == "__main__":
    _cli = _parser.parse_args()  # --help triggers sys.exit(0) here

# ── Third-party imports ──────────────────────���───────────────────────
from pypdf import PdfReader

from rag_utils import (
    HASH_FILE,
    PROCESSED_DIR,
    RAW_DIR,
    ProjectSettings,
    build_embedder,
    configure_stdio,
)
from vector_store import PgVectorStore, StoredChunk


SUPPORTED_EXTS = {".md", ".txt", ".pdf"}


@dataclass(frozen=True)
class SourceDocument:
    raw_path: Path
    processed_path: Path
    source_key: str
    raw_format: str
    sha256: str


def sha256_file(path: Path) -> str:
    hasher = hashlib.sha256()
    hasher.update(path.read_bytes())
    return hasher.hexdigest()


def load_state() -> dict:
    if not HASH_FILE.exists():
        return {"meta": {}, "files": {}}
    return json.loads(HASH_FILE.read_text(encoding="utf-8"))


def save_state(*, settings: ProjectSettings, files: dict[str, str], embedder_info: dict) -> None:
    payload = {
        "meta": {
            "fingerprint": settings.pipeline_fingerprint(),
            "embedder": embedder_info,
            "supported_extensions": sorted(SUPPORTED_EXTS),
        },
        "files": files,
    }
    HASH_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def iter_raw_documents() -> list[SourceDocument]:
    documents: list[SourceDocument] = []
    if not RAW_DIR.exists():
        return documents

    for raw_path in sorted(RAW_DIR.rglob("*")):
        if not raw_path.is_file():
            continue
        if raw_path.suffix.lower() not in SUPPORTED_EXTS:
            continue
        relative = raw_path.relative_to(RAW_DIR)
        source_key = relative.as_posix()
        processed_path = (PROCESSED_DIR / relative).with_suffix(".txt")
        documents.append(
            SourceDocument(
                raw_path=raw_path,
                processed_path=processed_path,
                source_key=source_key,
                raw_format=raw_path.suffix.lower().lstrip("."),
                sha256=sha256_file(raw_path),
            )
        )
    return documents


def read_text_file(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", b"", 0, 1, f"Unable to decode text file: {path}")


def extract_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    pages: list[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if not page_text.strip():
            continue
        page_text = re.sub(r"(\w)-\n(\w)", r"\1\2", page_text)
        page_text = re.sub(r"(?<!\n)\n(?!\n)", " ", page_text)
        page_text = re.sub(r"\n{3,}", "\n\n", page_text)
        pages.append(page_text.strip())
    return "\n\n".join(pages)


def extract_raw_text(document: SourceDocument) -> str:
    if document.raw_path.suffix.lower() == ".pdf":
        return extract_pdf_text(document.raw_path)
    return read_text_file(document.raw_path)


def clean_text(text: str, *, raw_format: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\ufeff", "")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"<[^>]+>", " ", text)

    if raw_format in {"md", "txt"}:
        text = re.sub(r"!\[.*?\]\(.*?\)", " ", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = text.replace("```", "\n")
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
        text = re.sub(r"(?m)^\s*[-*+]\s+", "- ", text)
        text = re.sub(r"(?m)^\s*\d+\.\s+", "- ", text)

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def split_long_unit(unit: str, chunk_size: int) -> list[str]:
    pieces: list[str] = []
    sentences = [part.strip() for part in re.split(r"(?<=[.!?。！？])\s+", unit) if part.strip()]
    if not sentences:
        sentences = [unit]

    current = ""
    for sentence in sentences:
        if len(sentence) > chunk_size:
            if current:
                pieces.append(current.strip())
                current = ""
            for start in range(0, len(sentence), chunk_size):
                pieces.append(sentence[start : start + chunk_size].strip())
            continue

        candidate = sentence if not current else f"{current} {sentence}"
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            pieces.append(current.strip())
            current = sentence

    if current:
        pieces.append(current.strip())
    return [piece for piece in pieces if piece]


def chunk_text(text: str, *, chunk_size: int, chunk_overlap: int) -> list[str]:
    units = [unit.strip() for unit in re.split(r"\n\s*\n", text) if unit.strip()]
    if not units:
        return []

    base_chunks: list[str] = []
    current = ""

    for unit in units:
        if len(unit) > chunk_size:
            if current:
                base_chunks.append(current.strip())
                current = ""
            base_chunks.extend(split_long_unit(unit, chunk_size))
            continue

        candidate = unit if not current else f"{current}\n\n{unit}"
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            base_chunks.append(current.strip())
            current = unit

    if current:
        base_chunks.append(current.strip())

    if not base_chunks:
        return []

    chunks: list[str] = []
    for index, chunk in enumerate(base_chunks):
        if index == 0 or chunk_overlap <= 0:
            chunks.append(chunk)
            continue
        prefix = base_chunks[index - 1][-chunk_overlap:].strip()
        merged = chunk if not prefix or chunk.startswith(prefix) else f"{prefix}\n{chunk}"
        chunks.append(merged.strip())

    if len(chunks) == 1:
        return chunks
    return [chunk for chunk in chunks if len(chunk) >= 80]


def source_doc_ids(source_key: str, total_chunks: int) -> list[str]:
    prefix = hashlib.sha1(source_key.encode("utf-8")).hexdigest()[:12]
    return [f"{prefix}-{index:04d}" for index in range(total_chunks)]


def collection_metadata(settings: ProjectSettings, embedder) -> dict[str, object]:
    metadata = settings.pipeline_fingerprint()
    metadata.update(
        {
            "embedding_provider_actual": embedder.provider_name,
            "embedding_model_actual": embedder.model_name,
            "embedding_backend": embedder.backend_description,
        }
    )
    return metadata


def reset_processed_dir() -> None:
    if PROCESSED_DIR.exists():
        shutil.rmtree(PROCESSED_DIR)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def ensure_processed_dirs(documents: list[SourceDocument]) -> None:
    for document in documents:
        document.processed_path.parent.mkdir(parents=True, exist_ok=True)


def process_documents(
    documents: list[SourceDocument],
    *,
    changed_keys: set[str],
) -> list[SourceDocument]:
    processed: list[SourceDocument] = []
    for document in documents:
        if document.source_key not in changed_keys:
            continue
        raw_text = extract_raw_text(document)
        cleaned_text = clean_text(raw_text, raw_format=document.raw_format)
        document.processed_path.parent.mkdir(parents=True, exist_ok=True)
        document.processed_path.write_text(cleaned_text, encoding="utf-8")
        processed.append(document)
        print(f"  processed {document.source_key} -> {document.processed_path.relative_to(PROCESSED_DIR)}")
    return processed


def delete_removed_processed(old_files: dict[str, str], new_files: dict[str, str]) -> list[str]:
    removed = sorted(set(old_files) - set(new_files))
    for source_key in removed:
        processed_path = (PROCESSED_DIR / Path(source_key)).with_suffix(".txt")
        if processed_path.exists():
            processed_path.unlink()
    return removed


def build_index(*, rebuild: bool) -> None:
    settings = ProjectSettings.from_env()
    state = load_state()
    old_files: dict[str, str] = state.get("files", {})
    old_fingerprint = state.get("meta", {}).get("fingerprint", {})
    fingerprint_changed = old_fingerprint != settings.pipeline_fingerprint()
    effective_rebuild = rebuild or fingerprint_changed

    if fingerprint_changed and not rebuild:
        print("Configuration changed since the last index build, so a full rebuild is required.")

    documents = iter_raw_documents()
    if not documents:
        print(f"No supported files found under {RAW_DIR}")
        return

    if effective_rebuild:
        reset_processed_dir()
    else:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    new_files = {document.source_key: document.sha256 for document in documents}
    removed_keys = [] if effective_rebuild else delete_removed_processed(old_files, new_files)
    changed_keys = (
        {document.source_key for document in documents}
        if effective_rebuild
        else {
            document.source_key
            for document in documents
            if old_files.get(document.source_key) != document.sha256
        }
    )

    if not effective_rebuild and not changed_keys and not removed_keys:
        print("No file changes detected. Vector index is already up to date.")
        return

    print("=" * 70)
    print("Step 1/4 - Cleaning raw documents")
    print("=" * 70)
    ensure_processed_dirs(documents)
    processed_docs = process_documents(documents, changed_keys=changed_keys)
    print(
        f"Processed {len(processed_docs)} document(s); removed {len(removed_keys)} deleted source(s)."
    )

    print("\n" + "=" * 70)
    print("Step 2/4 - Initializing embedding backend")
    print("=" * 70)
    embedder, notes = build_embedder(settings)
    for note in notes:
        print(f"  note: {note}")
    print(f"  provider: {embedder.provider_name}")
    print(f"  model:    {embedder.model_name}")

    print("\n" + "=" * 70)
    print("Step 3/4 - Opening local vector store")
    print("=" * 70)
    store = PgVectorStore(settings.pgvector_connection_string)
    if effective_rebuild:
        store.reset()
    store.set_metadata(collection_metadata(settings, embedder))

    for source_key in removed_keys:
        deleted = store.delete_source(source_key)
        print(f"  removed vectors for {source_key} ({deleted} chunk(s))")

    print("\n" + "=" * 70)
    print("Step 4/4 - Chunking, embedding, and upserting")
    print("=" * 70)
    indexed_chunks = 0
    for document in processed_docs:
        text = document.processed_path.read_text(encoding="utf-8")
        chunks = chunk_text(
            text,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        if not chunks:
            print(f"  skipped {document.source_key} (no chunk survived cleaning)")
            store.delete_source(document.source_key)
            continue

        store.delete_source(document.source_key)
        embeddings = embedder.encode(chunks)
        ids = source_doc_ids(document.source_key, len(chunks))
        records = [
            StoredChunk(
                doc_id=ids[index],
                text=chunk,
                embedding=embeddings[index],
                metadata={
                    "source": document.source_key,
                    "source_name": Path(document.source_key).name,
                    "processed_path": document.processed_path.relative_to(PROCESSED_DIR).as_posix(),
                    "raw_format": document.raw_format,
                    "chunk_index": index,
                    "total_chunks": len(chunks),
                    "char_count": len(chunk),
                    "sha256": document.sha256,
                },
            )
            for index, chunk in enumerate(chunks)
        ]
        store.upsert_chunks(records)
        indexed_chunks += len(chunks)
        print(f"  indexed {document.source_key}: {len(chunks)} chunk(s)")

    embedder_info = {
        "provider_actual": embedder.provider_name,
        "model_actual": embedder.model_name,
        "backend": embedder.backend_description,
    }
    save_state(settings=settings, files=new_files, embedder_info=embedder_info)

    print("\n" + "=" * 70)
    print("Completed index update")
    print("=" * 70)
    print(f"Indexed documents this run: {len(processed_docs)}")
    print(f"Indexed chunks this run:    {indexed_chunks}")
    print(f"Deleted sources this run:   {len(removed_keys)}")
    print(f"Vector store total chunks:  {store.count()}")
    print(f"Vector store:               pgvector")


def main() -> None:
    configure_stdio()
    build_index(rebuild=_cli.rebuild)


if __name__ == "__main__":
    main()
