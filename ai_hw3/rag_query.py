from __future__ import annotations

import argparse
import re
import sys

# ── Parse CLI args before heavy imports so --help works without deps ─
_parser = argparse.ArgumentParser(
    description="Query the local RAG index and answer with source-grounded citations.",
    epilog=(
        "Examples:\n"
        "  python rag_query.py\n"
        '  python rag_query.py --query "What is Chain-of-Thought prompting?"\n'
        '  python rag_query.py --query "Compare ReAct and RAG" --top-k 6 --show-context'
    ),
    formatter_class=argparse.RawDescriptionHelpFormatter,
)
_parser.add_argument("--query", type=str, help="Single question to answer.", default=None)
_parser.add_argument(
    "--top-k",
    type=int,
    default=5,
    help="How many retrieved chunks to keep after diversification.",
)
_parser.add_argument(
    "--model",
    type=str,
    default=None,
    help="Chat model name routed through the LiteLLM gateway.",
)
_parser.add_argument(
    "--show-context",
    action="store_true",
    help="Print the retrieved chunks after the final answer.",
)
if __name__ == "__main__":
    _cli = _parser.parse_args()  # --help triggers sys.exit(0) here

# ── Third-party imports ──────────────────────────────────────────────
from llm_client import chat_completion
from rag_utils import (
    ProjectSettings,
    SearchHit,
    choose_embedder_from_collection,
    configure_stdio,
    diversify_hits,
)
from vector_store import PgVectorStore


MAX_HISTORY_TURNS = 4


class RAGQueryEngine:
    def __init__(self, *, settings: ProjectSettings, model_name: str, top_k: int) -> None:
        self.settings = settings
        self.model_name = model_name
        self.top_k = top_k
        self.history: list[dict[str, str]] = []

        self.store = PgVectorStore(self.settings.pgvector_connection_string)
        if self.store.count() == 0:
            raise RuntimeError(
                f"Vector store `{self.settings.collection_name}` is empty. "
                "Run `python data_update.py --rebuild` first."
            )

        self.embedder, embedder_notes = choose_embedder_from_collection(
            self.settings, self.store.get_metadata()
        )
        for note in embedder_notes:
            print(f"note: {note}")

        print(f"Index name: {self.settings.collection_name}")
        print(f"Chunks:     {self.store.count()}")
        print(f"Embedder:   {self.embedder.provider_name} / {self.embedder.model_name}")
        print(f"LLM model:  {self.model_name}")
        print()

    def retrieve(self, query: str) -> list[SearchHit]:
        query_embedding = self.embedder.encode([query])[0]
        raw_n = min(max(self.top_k * 8, 24), self.store.count())
        results = self.store.query(query_embedding, limit=raw_n, query_text=query)

        hits: list[SearchHit] = []
        for item in results:
            metadata = item["metadata"] or {}
            hits.append(
                SearchHit(
                    doc_id=str(item["doc_id"]),
                    text=str(item["text"]),
                    source=str(metadata.get("source", "unknown")),
                    chunk_index=int(metadata.get("chunk_index", 0)),
                    total_chunks=int(metadata.get("total_chunks", 1)),
                    distance=float(item["distance"]),
                    raw_format=str(metadata.get("raw_format", "unknown")),
                )
            )

        hits.sort(key=lambda hit: hit.distance)
        return diversify_hits(
            hits,
            top_k=self.top_k,
            max_per_source=max(1, self.settings.max_chunks_per_source),
        )

    def rewrite_query_for_retrieval(self, question: str) -> str:
        if not re.search(r"[^\x00-\x7F]", question):
            return question

        try:
            rewritten = chat_completion(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Rewrite the user question into a compact English retrieval query "
                            "for an English prompt-engineering knowledge base. "
                            "Return one short line only, no bullets, no quotes."
                        ),
                    },
                    {"role": "user", "content": question},
                ],
                temperature=0.0,
                max_tokens=80,
            )
        except Exception:
            return question

        rewritten = rewritten.strip().splitlines()[0].strip()
        if len(rewritten.split()) < 3:
            return question
        return rewritten or question

    def build_messages(self, question: str, hits: list[SearchHit]) -> list[dict[str, str]]:
        context_blocks = []
        for index, hit in enumerate(hits, start=1):
            context_blocks.append(
                "\n".join(
                    [
                        f"[來源 {index}]",
                        f"檔案: {hit.source}",
                        f"格式: {hit.raw_format}",
                        f"片段: {hit.chunk_index + 1}/{hit.total_chunks}",
                        hit.text.strip(),
                    ]
                )
            )

        system_prompt = (
            "你是一個嚴謹的 Prompt Engineering 助教。"
            "請只根據提供的檢索內容回答，並用繁體中文作答。"
            "如果資料不足，請直接說明不知道或資料未涵蓋。"
            "回答時請在對應句末標註 [來源 n]。"
            "優先給出清楚結論，再補充重點與限制。"
        )
        user_prompt = (
            "以下是檢索到的參考內容：\n\n"
            + "\n\n---\n\n".join(context_blocks)
            + f"\n\n---\n\n問題：{question}"
        )

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.history[-MAX_HISTORY_TURNS * 2 :])
        messages.append({"role": "user", "content": user_prompt})
        return messages

    def answer(self, question: str) -> tuple[str, list[SearchHit], str]:
        retrieval_query = self.rewrite_query_for_retrieval(question)
        hits = self.retrieve(retrieval_query)
        if not hits:
            return "找不到相關內容，請先確認是否已建立索引。", [], retrieval_query

        messages = self.build_messages(question, hits)
        answer = chat_completion(
            model=self.model_name,
            messages=messages,
            temperature=0.2,
            max_tokens=1800,
        )

        self.history.append({"role": "user", "content": question})
        self.history.append({"role": "assistant", "content": answer})
        return answer, hits, retrieval_query


def format_sources(hits: list[SearchHit]) -> str:
    lines = ["參考來源："]
    for index, hit in enumerate(hits, start=1):
        lines.append(
            f"[{index}] {hit.source} | format={hit.raw_format} | "
            f"chunk={hit.chunk_index + 1}/{hit.total_chunks} | similarity={hit.similarity:.4f}"
        )
    return "\n".join(lines)


def interactive_mode(engine: RAGQueryEngine, *, show_context: bool) -> None:
    print("Interactive mode. Type `exit` or `quit` to stop.\n")
    while True:
        try:
            question = input("Question> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nStopped.")
            return

        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            print("Stopped.")
            return

        answer, hits, retrieval_query = engine.answer(question)
        print("\n" + answer + "\n")
        if retrieval_query != question:
            print(f"Retrieval query: {retrieval_query}\n")
        print(format_sources(hits))
        if show_context:
            print("\nRetrieved context:\n")
            for index, hit in enumerate(hits, start=1):
                print(f"[來源 {index}] {hit.source}\n{hit.text}\n")
        print("-" * 70)


def main() -> None:
    settings = ProjectSettings.from_env()
    model_name = _cli.model or settings.llm_model

    configure_stdio()

    try:
        engine = RAGQueryEngine(
            settings=settings,
            model_name=model_name,
            top_k=max(1, _cli.top_k),
        )
    except RuntimeError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    if _cli.query:
        answer, hits, retrieval_query = engine.answer(_cli.query)
        print(answer)
        print()
        if retrieval_query != _cli.query:
            print(f"Retrieval query: {retrieval_query}")
            print()
        print(format_sources(hits))
        if _cli.show_context:
            print("\nRetrieved context:\n")
            for index, hit in enumerate(hits, start=1):
                print(f"[來源 {index}] {hit.source}\n{hit.text}\n")
        return

    interactive_mode(engine, show_context=_cli.show_context)


if __name__ == "__main__":
    main()
