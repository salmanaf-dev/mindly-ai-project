# Optional Mindly Assistant foundation

Classification is primary academic deliverable. GET /chatbot provides a public
wellbeing-support UI and POST /api/chatbot answers only curhatan, mental wellbeing, or
reviewed campus-support questions.
Existing screening runs with no LLM key and never imports assistant modules.
No real provider call, medical source, approved knowledge document or clinical result
is created by this refactor. Both features default **disabled**.

## Configuration

Set configuration in ignored root `.env` or export environment variables explicitly.
Environment variables override `.env`; neither values nor chat content are logged.

| Variable | Default / meaning |
|---|---|
| LLM_ENABLED | false; enable only after reviewing privacy/provider terms |
| LLM_BASE_URL | empty; operator's OpenAI-compatible API root, including /v1 if required |
| LLM_API_KEY | empty; secret, never commit or log |
| LLM_MODEL | empty; operator-selected actual supported model identifier |
| LLM_TEMPERATURE | .2, finite0–2 |
| LLM_MAX_TOKENS | 512, integer1–4096 |
| LLM_TIMEOUT | 15 seconds, finite(0,120] |
| RAG_ENABLED | true; set false to disable local retrieval/answer pipeline |

Remote URLs require HTTPS; HTTP accepted only for localhost loopback development.
No redirects or automatic retries; no implicit provider/model defaults. ChatClient.chat(question,
reference_data=...) sends OpenAI-compatible POST /chat/completions with fixed system policy.
LLMError.code: disabled, missing_configuration, invalid_configuration, unsafe_input,
invalid_context, timeout, rate_limited, authentication_failed, provider_unavailable,
invalid_response, unsafe_response. Provider bodies/keys/user text are absent from errors.
Disabled extension does not parse irrelevant numeric settings or affect Flask startup.

## Reviewed local knowledge

Only public reviewed Markdown in data/knowledge_base/{mental_wellbeing,student_support,
campus_services,faq}. See its README for source/reviewer/privacy/status header format.
No fake references or pre-approved documents included. Real review is human responsibility,
not established by setting a metadata flag. Never index student/private counseling material.

With RAG_ENABLED=true, build locally without any LLM key:

```powershell
rtk proxy .venv/Scripts/python.exe -m ai.rag.ingest
```

No approved documents means clear refusal and no empty/fake index. Index lives under
ai/rag/storage/index.json and may be committed after public-source review. Character chunks800 overlap100; local
HashingVectorizer512, normalized cosine retrieval, default top3/minscore.2.
This lexical baseline is not a semantic/clinical model; matching may be insufficient.
save_store(records,path,embedder=...) and LocalRetriever(path,embedder=...) allow
replacement without coupling Flask. A replacement retriever implements search(question)
and returns reviewed source records. No Chroma service/install needed for this scope.
Current JSON index capped at2000 chunks/50MB. Rebuild with same embedder/version when changing it.

Standalone usage after operator config and human-reviewed index:

```python
from ai.rag.pipeline import answer_question
from ai.rag.retriever import LocalRetriever

result = answer_question(
    "Di mana mencari informasi dukungan mahasiswa?",
    retriever=LocalRetriever("ai/rag/storage/index.json"),
)
```

Returned dict has answer plus cited source URLs/titles/IDs when retrieval succeeds. Missing
or weak retrieval uses LLM conversation mode without sources; unavailable LLM or invented
citation returns an explicit safe response or a cited KB extract.
No student state, session, questionnaire, result, identity or conversation history is passed.
The system prompt limits answers to wellbeing/support questions. It must decline unrelated
social chat, romance questions, food recommendations, entertainment, and other out-of-scope
requests, but may invite a user to describe the wellbeing impact of a relationship issue. No
input/output persistence or raw-body logging.

## Safety boundary and remaining tasks

Policy: informational wellbeing support only; never diagnosis, clinical labeling,
medication, counseling replacement or emergency-monitoring claims. Crisis cue gets local
message to seek local emergency help/trusted person, without invented official contacts.
Sensitive/clinical input guards run before network. Known injection patterns in retrieved
text are rejected; remaining text is JSON quoted user data beneath fixed system policy.
Sources must be approved/public, output citations must match retrieved IDs; common unsafe
output claims are refused. No external retrieval tools, system-role documents or tool execution.

These guards are starter controls, not complete PII detection, prompt-injection protection,
medical-safety certification or factual entailment verification. Citation presence alone cannot
prove a claim is supported. Output is plain text data, not trusted HTML. Public conversation
uses only reviewed local KB, CSRF, input limits, safe rendering, and no chat logging. External
LLM use still requires provider/privacy review. Firdaus verifies provider behavior; Annisa
curates actual sources. Sensitive student support workflows remain outside external LLM processing.
