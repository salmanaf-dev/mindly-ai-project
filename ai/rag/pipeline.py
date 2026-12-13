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
    """Standalone, opt-in informational boundary. No screening context or conversation storage."""

    def result(answer, sources=()):
        return {"answer": safe_answer(answer), "sources": list(sources)}

    if os.getenv("RAG_ENABLED", "false").lower() not in ("true", "1"):
        return result("Mindly Assistant belum diaktifkan.")
    blocked = blocked_reply(question)
    if blocked:
        return result(blocked)
    greeting = greeting_reply(question)
    if greeting:
        return result(greeting)
    try:
        hits = retriever.search(question) if retriever is not None else []
        if not hits:
            return result(UNVERIFIED)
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
            return result(UNVERIFIED)
        return result(answer, [source for source in sources if source["id"] in cited])
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return result(UNVERIFIED)