import json
import os
import re

from ai.llm.client import ChatClient, LLMError
from ai.llm.safety import (
    UNVERIFIED,
    blocked_reply,
    contains_instructions,
    greeting_reply,
    safe_answer,
    unsafe_claim,
)
from ai.rag.retriever import validate_records


def _extractive_fallback(hits: list[dict], sources: list[dict]) -> tuple[str, list[dict]]:
    """Menyusun jawaban ringkas langsung dari dokumen terverifikasi saat LLM tidak tersedia."""
    top_hit = hits[0]
    top_source = sources[0]

    lines = []
    for raw_line in top_hit["text"].splitlines():
        clean = re.sub(r"^#+\s*", "", raw_line).strip()
        clean = clean.replace("**", "").replace("`", "")
        if clean:
            lines.append(clean)

    summary = "\n".join(lines[:6]).strip()
    if len(summary) > 480:
        summary = summary[:477].rsplit(" ", 1)[0] + "..."

    answer = f"Berdasarkan {top_hit['title']} [{top_source['id']}]:\n{summary}"
    if unsafe_claim(answer):
        return UNVERIFIED, []
    return answer, [top_source]


def answer_question(question: str, retriever=None, client=None) -> dict:
    """Chat with optional reviewed context. No screening context or conversation storage."""

    def result(answer, sources=()):
        return {"answer": safe_answer(answer), "sources": list(sources)}

    blocked = blocked_reply(question)
    if blocked:
        return result(blocked)
    greeting = greeting_reply(question)
    if greeting:
        return result(greeting)
    try:
        rag_enabled = os.getenv("RAG_ENABLED", "true").lower() in ("true", "1")
        hits = retriever.search(question) if rag_enabled and retriever is not None else []
        if not hits:
            try:
                answer = (client if client is not None else ChatClient()).chat(
                    question, reference_data=""
                )
            except LLMError:
                return result(UNVERIFIED)
            return result(answer if not unsafe_claim(answer) else UNVERIFIED)
        validate_records(hits)
        if any(contains_instructions(row["text"]) for row in hits):
            return result(UNVERIFIED)
        sources = [
            {"id": f"S{i}", "url": row["source"], "title": row["title"]}
            for i, row in enumerate(hits, 1)
        ]
        # JSON serializes text as data; it never becomes a system/developer message.
        context = json.dumps(
            [
                {"id": source["id"], "text": row["text"], "source": source["url"]}
                for source, row in zip(sources, hits, strict=True)
            ],
            ensure_ascii=False,
        )
        try:
            answer = (client if client is not None else ChatClient()).chat(
                question, reference_data=context
            )
        except LLMError:
            fallback_answer, fallback_sources = _extractive_fallback(hits, sources)
            return result(fallback_answer, fallback_sources)

        cited = set(re.findall(r"\[(S\d+)\]", answer))
        allowed = {source["id"] for source in sources}
        if not cited or not cited <= allowed or unsafe_claim(answer):
            fallback_answer, fallback_sources = _extractive_fallback(hits, sources)
            return result(fallback_answer, fallback_sources)
        return result(answer, [source for source in sources if source["id"] in cited])
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        try:
            answer = (client if client is not None else ChatClient()).chat(
                question, reference_data=""
            )
        except LLMError:
            return result(UNVERIFIED)
        return result(answer if not unsafe_claim(answer) else UNVERIFIED)
