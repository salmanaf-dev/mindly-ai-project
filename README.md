# Mindly

**Better Mind, Better Life.** Kelompok2 · Universitas Negeri Padang.
GitHub repository: [tugas-akhir-ai-k2](https://github.com/manndev-af/tugas-akhir-ai-k2).
Tim push ke `development`; Salman meninjau PR `development` ke `main` sebelum merge.

Student Stress Risk Classification remains primary academic deliverable.
Educational screening supports counselor review; **not a medical or psychological diagnosis**.
Synthetic models are not clinically validated. Counseling remains voluntary.

## Run locally

Windows PowerShell, from repository root:

```powershell
rtk proxy uv venv --python 3.12 .venv
rtk proxy uv pip install --python .venv/Scripts/python.exe -r requirements-dev.txt
rtk proxy .venv/Scripts/python.exe run.py --setup
rtk proxy .venv/Scripts/python.exe run.py
```

Open http://127.0.0.1:5000. Linux uses `.venv/bin/python`; full setup, counselor
provisioning, environment exports and development checks: [development guide](docs/guides/development.md).
RTK is workspace tooling; on machines without it omit `rtk proxy`. Python3.12 required.
`.env.example` lists variables; `.env` is not loaded automatically.

## Where to work

| Folder | Purpose | Owner |
|---|---|---|
| app | Flask, routes/services/SQLite/auth, templates and native CSS/JS | Fajar |
| ai/ml | Models, train/CV/improve/evaluate/predict, artifacts | Firdaus; fairness Najla |
| ai/llm, ai/rag | Optional assistant foundations, disabled by default | Firdaus AI / Annisa KB / Fajar integration / Najla safety |
| data | Dataset scripts, datasets and reviewed public knowledge | Annisa |
| shared | Ordered features, labels, validation schemas | Salman, reviewed with affected owners |
| tests, reports | Verification and reproducible evidence; no invented results | Najla with all members |
| docs | PROJECT / ARCHITECTURE / API / TASKS / LOGBOOK / ETHICS / guides / references | Salman with all members |

`app/` contains the complete web application within **one Flask process**.
Screening never calls LLM/RAG. Existing auth, consent, CSRF and minimal audit logs remain.
Trained artifacts belong in `ai/ml/artifacts/model.joblib` and `metadata.json`.
Valid artifacts load once per process/path; restart server after replacement. No training at startup.
No model exists yet: valid screening returns controlled503. Tests use clearly labeled mocks only.

## Checks and next work

```powershell
rtk proxy .venv/Scripts/python.exe -m pytest -q
rtk proxy .venv/Scripts/python.exe -m ruff check .
rtk proxy .venv/Scripts/python.exe -m ruff format --check .
rtk proxy .venv/Scripts/python.exe run.py --smoke-test
```

CSS biasa diedit langsung di app/static/css/global.css dan disajikan Flask.
UI juga memuat runtime Tailwind yang sudah dibundel di repository; tidak perlu
Node.js, npm, CDN, atau build aset saat menjalankan aplikasi. Dependensi Python tetap.
LLM uses stdlib HTTP; RAG uses installed NumPy/sklearn, with replaceable embeddings/retrieval.
No API key, provider, vector service, or model download needed for screening.

Panduan anggota: [Salman](docs/guides/project-manager.md),
[Annisa](docs/guides/data-engineer.md), [Firdaus](docs/guides/model-engineer.md),
[Fajar](docs/guides/app-engineer.md), [Najla](docs/guides/qa-ethics.md).

- [Assistant setup, safety and limits](docs/guides/assistant.md)
- [Architecture](docs/ARCHITECTURE.md), [API](docs/API.md),
  [model contract](docs/API.md), [data dictionary](data/README.md)
- [Migration plan](docs/ARCHITECTURE.md), [refactor report](docs/ARCHITECTURE.md),
  [complete tree](docs/directory-tree.txt), [academic traceability](docs/PROJECT.md)
- [Owned backlog](docs/TASKS.md), [experiment plan](docs/ARCHITECTURE.md),
  [ethics/consent](docs/ETHICS.md), [model card](reports/model/model_card.md)

Dataset800 seed2, validator and EDA are implemented and covered by regression tests.
Four required models, CV5, improvements, final evaluation, fairness and browser testing
remain explicit owned TODOs. No scores or academic approvals fabricated.
Final submission12 December2026 23:59WIB; presentation14 December. L1–L7, report Abstract+Ch1–6,
>=8 verified APA references, slide8–12, video1–2min and tagv1.0 remain required.
Every member contributes code, actual commits, docs, logbook and presentation.
Alur Git tim dan perintah push: [panduan development](docs/guides/development.md).
