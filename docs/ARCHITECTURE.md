# Arsitektur saat ini

Review CI 6 Desember 2026: sesuai permintaan pengguna, Ruff I (urutan import)
dan E501 (panjang baris) tidak diwajibkan. Pemeriksaan formatter di CI dihapus
agar tidak memaksakan pemecahan baris; formatter tetap alat opsional lokal.
Pemecahan baris kosmetik pada kode tim dibatalkan; lint lain, tes dan smoke test tetap wajib.
Perbaikan DE-02/DE-03 diotorisasi pengguna: validator dataset memakai
shared.schemas.validate_features agar kontrak integer/bool/rentang sama dengan aplikasi.
EDA hanya mengganti bagian bertanda mindly-eda di README; bagian manual dipertahankan,
penanda rusak ditolak sebelum menulis. Tes regresi milik QA memverifikasi kedua bug.
Dependensi lintas pemilik: data (Annisa), kontrak shared (Salman, tanpa perubahan),
tes (Najla); tidak mengubah formula/RNG, fitur, label, model atau privasi.

Satu Flask di app/: routes, services, database.py, templates dan static.
ai/ml/models.py memuat factory dan ekspor; train.py memuat CV/perbandingan/pelatihan;
improve.py memuat tuning/threshold; evaluate.py memuat evaluasi/error/fairness;
predict.py memuat inferensi dan cache model. shared/features.py memuat fitur serta label.
data/generate.py memuat generator/validator; preprocess.py split; analyze.py EDA.
LLMConfig/LLMError di ai/llm/client.py. Chunking di ai/rag/ingest.py;
embedding/vector store di retriever.py. Seluruh kemampuan sebelumnya dipertahankan.

Setup: python run.py --setup. Server: python run.py. Smoke: python run.py --smoke-test.
Indeks pengetahuan: python -m ai.rag.ingest (flag RAG dan dokumen reviewed diperlukan).
Dataset sintetis dan artefak model tepercaya tersedia di repository; eksperimen tetap
memakai laporan reproducible dan tidak melatih model saat startup.
Halaman /chatbot hanya menjelaskan status fondasi; tidak menerima percakapan eksternal.
CSS halaman berisi aturan aktual; JavaScript hanya dibuat untuk perilaku yang digunakan.
Tidak ada file chatbot.js/prioritas.js kosong atau artefak model palsu.
DB dan secret di instance/ tidak dipindah atau diubah selama migrasi.

Dokumen di bawah mempertahankan keputusan, persyaratan dan bukti historis.
Status/jalur historis harus dibaca bersama pemetaan struktur di atas.

---

# Arsitektur Mindly

Modular monolith, Python 3.12, Flask factory + Blueprints, Jinja2, CSS biasa lokal,
JavaScript native, SQLite, scikit-learn. Tidak memerlukan layanan berbayar.

```mermaid
flowchart TD
  UI[Application: Jinja2 dan JavaScript] --> API[API: Flask Blueprints dan schema]
  API --> S[Services: screening dan otorisasi]
  S --> M[Model: inferensi artefak lokal tepercaya]
  S --> R[Data: repository SQLite]
  M --> C[Kontrak delapan fitur]
  API --> C
  R --> A[(Audit minimal)]
  R --> P[(Antrean konselor terbatas)]
```

`create_app()` mengatur konfigurasi, CSRF, error, headers, dan koneksi per request.
`run.py --setup` menyiapkan secret lokal dan tabel tanpa menghapus data.
Rute memvalidasi input; service mengoordinasi inferensi dan transaksi; repository
memakai parameter SQL. Pipeline model menangani scaling, bukan lapisan API.

Hasil hanya dikirim pada respons POST; tidak ada URL hasil publik atau penyimpanan browser.
ID acak tidak memiliki pemetaan ke identitas: antrean mendukung demo tinjauan, belum
mendukung menghubungi mahasiswa. Alur kontak sukarela perlu keputusan privasi terpisah.

Pemisahan tabel bukan pemisahan hak akses DB: proses Flask memegang keduanya.
File DB, secret, dan artefak dibatasi pada operator lokal; `/prioritas` memerlukan role konselor.
Model valid dimuat sekali per proses/path saat factory berjalan, lalu dipakai ulang.
Server wajib direstart setelah penggantian artefak. Tidak melatih saat startup/prediksi.

Struktur monorepo: app memuat satu server Flask; app memuat templates/pages
dan static. Root instance/ tetap menyimpan DB/secret lokal. shared/ berisi fitur,
label dan validasi; ai/ml berisi eksperimen dan inferensi murni.
data memuat persiapan data, terpisah data/datasets dan knowledge_base.

ai/llm dan ai/rag hanya ekstensi opsional, default nonaktif. Tidak dipanggil screening.
RAG lokal memakai HashingVectorizer dan cosine similarity NumPy, JSON tanpa pickle,
antarmuka embedder/retriever dapat diganti saat diperlukan. Tidak ada server vektor
atau dependency baru. Kebijakan sumber dan batas safety: ../guides/assistant.md.

Fondasi tersedia, bukan produk akhir: eksperimen, validasi data offline, audit fairness,
pengujian browser menyeluruh, retensi/penghapusan data dan hardening deployment masih TODO.
Lihat [backlog](TASKS.md). CSS/JS disajikan langsung oleh Flask tanpa Node.js atau build aset.


---

# Keputusan dan kebutuhan konfirmasi

Permintaan penyederhanaan terbaru: satukan Flask/web di app/, ML di ai/ml/,
ratakan data dan tests; ringkas dokumen utama tanpa membuang persyaratan akademik.
Dependensi lintas pemilik: Fajar (Flask/template), Firdaus (import/artefak ML),
Annisa (data), Najla (regresi), Salman (kontrak/CI/panduan). Perubahan nama dan
penggabungan modul diperlukan agar import dan setup sesuai struktur pengguna.
Pertahankan seluruh tes, TODO anggota, DB/secret lokal, pemetaan probabilitas,
CSRF/consent/otorisasi dan flag AI nonaktif. Artefak model belum tersedia;
jangan membuat model.joblib atau metadata palsu. Halaman chatbot hanya status
fondasi nonaktif, tanpa membuka percakapan eksternal sebelum review manusia.

Kontrak UI mengizinkan runtime Tailwind self-contained yang sudah dibundel di
app/static/js/ tanpa Node.js, npm, CDN, atau build aset saat runtime.
Dependency lintas pemilik: app (Fajar), CI/arsitektur (Salman), verifikasi (Najla).
CSS biasa di app/static/css/global.css tetap menjadi sumber langsung untuk aturan
komponen non-Tailwind. Acceptance: Flask menyajikan seluruh CSS/JS lokal, tampilan
responsif dan fokus keyboard dipertahankan, tes/lint/smoke lulus dengan Python saja.

Refactor monorepo dan ekstensi AI opsional diotorisasi pengguna pada permintaan lanjutan.
Rencana, audit awal, dependency lintas pemilik dan urutan migrasi:
migration-plan.md. Klasifikasi tetap luaran utama; LLM/RAG nonaktif default.

Status semua konfirmasi dosen: **belum dikonfirmasi**. Tidak ada persetujuan yang diasumsikan.

| ID | Konflik / kebutuhan | Keputusan sementara | Pemilik / tindak lanjut |
|---|---|---|---|
| ADR-01 | Umum hlm. 6 meminta confusion matrix data uji pada Sprint 1; khusus hlm. 7 menyimpan uji sekali di akhir | Matriks awal dari OOF latih; test 20% disegel sampai model/threshold ditetapkan | Salman konfirmasi dosen sebelum L4 |
| ADR-02 | Khusus hlm. 6: log hanya ID/waktu/kategori, tetapi antrean harus terurut probabilitas | Tabel audit minimal + tabel probabilitas tinggi terbatas konselor, transaksi atomik | Salman + Najla konfirmasi dosen sebelum demo |
| ADR-03 | Khusus Â§4 recall tinggi minimal .80, tabel Â§10 minimum .75; prompt target .80 | Target rekayasa .80, aspirasi .85; .75 hanya konteks rubrik, bukan target yang dijanjikan | Firdaus + Salman konfirmasi interpretasi |
| ADR-04 | PDF mencontohkan ID berurutan R1000; prompt meminta ID acak | UUID independen RNG fitur. Seed data 2 dan formula/draw order tetap; split/CV 42 | Annisa dokumentasikan saat DE-01 |
| ADR-05 | Kontrak threshold belum menjelaskan fallback saat p tinggi di bawah ambang | Jika p tinggi >= ambang, pilih tinggi; selain itu argmax seluruh kelas aktual. Ambang promosi tidak melarang tinggi sebagai argmax | Firdaus menyamakan OOF, ekspor dan inferensi |
| ADR-06 | Model belum tersedia | HTTP 503; tidak ada prediksi palsu. Mock hanya di tests | Fajar pertahankan batas saat integrasi |
| ADR-07 | Privacy-by-default dan kebutuhan menyusun prioritas tanpa identitas | Tidak simpan kontak/jawaban/gender. Antrean belum bisa menghubungi pemilik ID | Fajar + Najla rancang kontak sukarela terpisah jika disetujui |
| ADR-08 | Runtime lokal default 3.13; prompt merekomendasikan 3.12 | Virtualenv 3.12.13, dependency nyata dipasang lalu dikunci; CI Python 3.12 | Salman |
| ADR-09 | Folder aktual tugas-akhir, remote tugas-akhir-ai-k2 sesuai instruksi pengguna terbaru | Git proyek terpisah dari folder induk; tim push development, PR ke main ditinjau Salman | Salman; publikasi awal diotorisasi pengguna; invite/tag tetap terpisah |
| ADR-10 | User meminta monorepo sederhana; Module6 mewajibkan model dimuat sekali | app dan app satu Flask; cache artefak tepercaya per proses/path, restart setelah mengganti model | Fajar/Firdaus; diterapkan |
| ADR-11 | LLM/RAG tambahan, bukan luaran klasifikasi | Stdlib OpenAI-compatible client, flag default false, tanpa route chatbot atau integrasi data screening | Firdaus/Fajar/Najla; fondasi saja |
| ADR-12 | Vector store sederhana tanpa dependency baru | JSON + local HashingVectorizer512 + cosine NumPy; embedder/search bisa diganti. Chroma hanya jika skala/semantic retrieval memerlukannya | Annisa/Firdaus |
| ADR-13 | Contoh Module6 menyimpan jawaban mentah pada log | Pertahankan minimisasi panduan khusus; jangan mengikuti logging mentah. Siapkan >=3 screenshot skenario untuk laporan Module6 | Najla/Fajar; screenshot TODO |

Perubahan lintas kepemilikan pada bootstrap diperlukan untuk kontrak bersama:
schema fitur dipakai Data/Model/App; service inferensi dipakai Model/App;
fixture dan tes memverifikasi App/QA; seluruhnya fondasi awal, bukan klaim kontribusi anggota.
Setelah bootstrap, dokumentasikan dependency, pemilik, dan kriteria perubahan sebelum mengubah modul orang lain.

CSS disunting langsung di app/static/css/global.css; runtime UI dibundel sebagai aset
statis dan CI hanya memerlukan Python.
README memakai uv yang menemukan Python3.12.13 karena launcher py lokal belum mengenalinya.


---

# Rencana eksperimen â€” Firdaus

Belum ada eksperimen atau skor proyek. Angka PDF adalah acuan dosen, bukan hasil tim.

1. Annisa menghasilkan dan memvalidasi 800 baris dengan seed data 2; catat checksum.
2. Split stratified 80/20 random_state42. Simpan indeks test; jangan menggunakannya
   saat pemilihan fitur, tuning, model atau threshold. Join fairness lewat indeks offline.
3. Pada training saja, StratifiedKFold5 shuffle seed42. Bandingkan Dummy most_frequent,
   Logistic Regression, Random Forest dan MLP dari candidate_models(). Scaling dalam
   Pipeline LogReg/MLP; fit scaler per fold. Simpan skor tiap fold dan ringkasan
   `reports/model/experiments/hasil_cv.csv`, berikut versi, konfigurasi, seed dan checksum data.
4. Simpan F1 latih vs validasi untuk diagnosis under/overfitting. Matriks awal memakai
   OOF kelas urut rendah/sedang/tinggi; tunggu konfirmasi ADR-01.
5. Minimal dua perbaikan: class_weight dan GridSearchCV f1_macro; threshold promosi tinggi
   dipilih dari probabilitas OOF latih. Jika mengestimasi efek seleksi tuning, gunakan
   nested CV atau jelaskan bias optimisme OOF sesudah tuning. Test tetap tidak disentuh.
6. Simpan before/after di `reports/model/experiments/hasil_perbaikan.csv`, kriteria seleksi dan tradeoff
   macro F1 / recall tinggi / high-as-low. Jangan mengklaim target pasti tercapai.
7. Bekukan model/threshold; fit latih; evaluasi test **sekali**. Laporkan P/R/F1 per kelas,
   macro F1, recall tinggi, multiclass OVR ROC-AUC jika terdefinisi, matriks3x3 eksplisit,
   jumlah tinggi diprediksi rendah. Simpan JSON/CSV/grafik lewat skrip.
8. Analisis faktor, kasus salah, pasangan kelas, dan audit recall L/P dengan n kelompok
   dan n kelas tinggi. Bedakan hubungan dari sebab-akibat; ketidakpastian sampel dijelaskan.
9. Ekspor artefak+metadata, model card, dan parity tes antara inferensi dan aturan eksperimen.

Artefak terencana: reports/experiments/<id>/config.json, folds.csv, final_metrics.json;
reports/data/confusion_matrix.png, roc.png; testing/fairness.md. Tidak dibuat dengan angka kosong.
Setiap tabel/gambar laporan harus memiliki perintah pembentuk dan eksperimen sumber.


---

# Rencana uji â€” Najla

Refactor menambah tes cache model satu kali, provider/timeout/rate-limit/auth/response,
flag default nonaktif, isolasi screening dari LLM, validasi sumber KB, retrieval
lokal/citation, input sensitif serta pola injection dan klaim tidak aman.
Semua provider dan dokumen pada tes adalah fixture, bukan bukti safety klinis/hasil nyata.

Tes starter memakai SQLite temporer dan model deterministik **khusus pengujian**.
Tidak membuktikan profil berisiko tertentu akan dikenali model terlatih.
Perintah: `python -m pytest -q` dan `python run.py --smoke-test`.

| Skenario wajib K Â§8 | Bukti starter | Acceptance final / status |
|---|---|---|
| 1 Profil tinggi: tidur4, SKS24, kerja24, dukungan1 | Pesan rujukan+threshold dengan mock | TODO QA-03: delapan fitur lengkap, model final, kategori tinggi dan rujukan |
| 2 Profil rendah: tidur8, olahraga4, dukungan5 | Pesan menjaga kebiasaan dengan mock | TODO QA-03: model final, profil lengkap, kategori rendah dan dukungan |
| 3 jam_tidur30 | Tes integrasi 400 | Tersedia |
| 4 dukungan_sosial hilang | Tes integrasi 400 | Tersedia |
| 5 Lima respons log tanpa identitas | Tes skema SQLite dan UUID unik | Tersedia dengan mock; ulang saat integrasi final |
| 6 Prioritas terurut dan catatan tinjauan | Login/akses/urutan tabel teruji | Tersedia dengan data tes; ulang model final |

Tes lain: batas minimum/maksimum, tipe salah, NaN/Infinity, consent invalid,
field tambahan, model hilang, metadata berbeda, classes_ teracak, tepat ambang,
startup, CSRF aktif, login gagal/logout, no-store, skema tanpa raw answers,
init-db idempoten, split tanpa overlap dan scaler dalam pipeline.

TODO QA-03: tests/e2e browser nyata keyboard/mobile/no-JS, HTML native invalid fields,
kontras, preservasi feedback, sesi expired, cookie Secure di HTTPS, kegagalan DB atomik,
JSON besar, probabilitas rusak, concurrency artefak dan semua enam skenario model final.
Gunakan fixtures sintetis, bukan data mahasiswa. Simpan bukti aktual di reports/testing.
Tidak menulis tes kosong atau menganggap TODO lulus.

Gerbang rilis: Ruff+format+pytest+smoke+CSS build lulus, hasil eksperimen reproducible,
fairness/etika/model card ditinjau, angka laporan=slide=reports, operator punya kontak resmi,
tidak ada secrets/data nyata, README diuji pada mesin presentasi.


---

# Modular monorepo migration plan

## Audit before changes

- Read AGENTS.md, README.md and three academic PDFs (general instructions, group guide,
  Module6 integration). Classification remains primary; optional assistant is extra scope
  explicitly authorized by user, replacing earlier ban on external LLM infrastructure.
- Baseline: 42 tests passed in15.52s. Existing UI/routes/consent/CSRF/auth/SQLite minimal
  logs/feature validation/model contract work. Data/experiments/export/fairness remain TODO.
- Git root is parent coursework directory; Mindly and neighboring coursework are untracked.
  No Git reset/clean/staging/commit/remote changes planned.
- instance/mindly.sqlite exists (20480 bytes), secret.key exists (contents not read).
  No trained model or dataset. Preserve instance paths and file bytes.
- Dependency graph: screening service calls predict_screening; three prediction tests
  depend on its contract. Shared feature schema feeds routes, validation, split, model tests.
  Imports are partly unresolved in graph because Git root is parent; verify with text and tests.

## Moves and dependencies

| Existing | Destination | Owners / dependency |
|---|---|---|
| app templates/static | app/templates, static | Fajar; Flask path config and native CSS |
| app factory/routes/services/database | app | Fajar; scripts, tests, run.py |
| app repository | app/database.py | Fajar; preserve SQL/schema/transaction |
| src contracts + app schema | shared/features.py, labels.py, schemas.py | Salman/Annisa/Firdaus/Fajar; all contracts |
| src data | data | Annisa; split/seed/formula TODO unchanged |
| src models/evaluation | ai/ml | Firdaus/Najla; preserve all TODOs and factories |
| models artifacts | ai/ml/artifacts | Firdaus/Fajar; model.joblib dan metadata.json tracked |
| data raw/processed | data/datasets/raw, processed | Annisa; dataset sintetis tracked, data nyata dilarang |
| docs reference/project/academic/technical/guides | categorized docs | Salman; repair relative links |
| reports model_card, figures, experiments | reports/model | Firdaus/Najla; preserve contents |

Documenting cross-owner changes here satisfies existing AGENTS.md dependency rule.
No ownership or completed-contribution claims are inferred from these moves.

## Implementation sequence

1. Move files with preflight collision and workspace-boundary checks; record hashes and mapping.
2. Update imports, Jinja page references, Flask explicit template/static/instance paths, CSS build.
3. Separate pure ML inference from Flask. Cache trusted loaded artifacts once per process
   and artifact directory; retain controlled503. Deployment reload requires server restart.
4. Add optional env-configured OpenAI-compatible HTTP client using stdlib, disabled by default.
5. Add local RAG foundation: reviewed public Markdown, chunks, local sklearn embeddings,
   NumPy similarity storage; interchangeable call interfaces, no Chroma dependency needed yet.
   No chatbot route, request logging, screening-context forwarding, or external calls at startup.
6. Add meaningful checks for model cache, provider errors, disabled flags, retrieval/source
   validation and injection boundaries. Preserve baseline checks and academic TODOs.
7. Refresh docs/AGENTS/README/CI/backlog/inventory; run lint, tests, smoke, CSS build.

## Academic requirements preserved

Four required models; exactly8 features/3 classes; generator800 seed2 formula unchanged;
80/20 stratified seed42, CV5 latih, scaler in pipelines; macroF1, high recall,
CM3x3, P/R/F1, error/fairness, >=2 improvements and before/after reports.
Final test remains untouched until selection. No fabricated model scores or citations.
Module6 requires model loaded once and >=3 scenario screenshots; privacy guide supersedes
Module6's illustrative raw-answer logging. Screenshot/report requirements remain QA TODO.

## Validation and rollback

Migration manifest records original/destination hashes. Verify instance files unchanged.
Run tests before/after, static build, smoke. Any failure fixed before declaring migration done.
Do not run destructive Git commands. If rollback needed, reverse documented file moves
only after checking collisions; preserve subsequent edits rather than overwriting them.


---

# Monorepo refactor report

Catatan pembaruan: kebutuhan Node.js/npm/CDN/build dihapus; runtime Tailwind yang
dibundel tetap menjadi aset statis UI.
Perintah build aset di bawah hanya bukti historis, bukan langkah setup saat ini.
CSS biasa kini disunting langsung di app/static/css/global.css.
Verifikasi setelah penghapusan build aset: 84 tes lulus (15.89 detik),
Ruff lint/format dan smoke test lulus. node_modules lokal ikut dihapus.

## Outcome

Beginner-friendly source layout, one Flask server, existing screening/auth/privacy behavior
preserved. Root directory name stays tugas-akhir; GitHub repository name ai-kelompok-02 unchanged.
No Git commits, remote creation, push, collaborator invitations or release tags performed.
Existing instance/mindly.sqlite and secret.key remain at original paths, untouched by migration.
Repository kini menyimpan dataset sintetis yang direview serta artefak model tepercaya;
data nyata dan secret tetap tidak boleh dikomit.

Flask explicitly serves app/templates and static with unchanged /static URL.
Routes/services/database live under app. Shared feature order, labels and validation
live under shared/. ML lifecycle modules moved to ai/ml, preparation to
data, datasets to data/datasets, docs grouped by audience. SQLite access flattened
into database/screening.py, consent schema moved into shared/schemas.py; no compatibility
shim package or duplicate source tree. All original academic TODOs retain owners/criteria.

ML inference is separate from Flask, validated trusted artifacts cached once per process/path
under lock, including concurrent first loads. Startup never trains. Missing/incompatible models
retain controlled503. Artifact replacements require server restart. Test mocks remain test-only.

## Optional assistant foundation

LLM: stdlib OpenAI-compatible client, env configuration, disabled default, bounded timeout,
safe timeout/auth/rate-limit/unavailable/invalid-response errors, no redirects/retries,
no provider/model/key hardcoded. LLM receives only general question and optionally retrieved
public references; a missing KB hit uses conversation mode without source citations.

RAG: source-reviewed public Markdown loading, bounded overlapping chunks, local sklearn
HashingVectorizer embeddings, NumPy cosine retrieval, atomic JSON vector storage, context
construction and checked citation IDs. Embedder and search interfaces replaceable. Local
lexical retrieval sufficient for starter; no Chroma service or model download introduced.
Knowledge categories exist but contain no actual documents. Index remains absent.

LLM/RAG never imported or called by screening routes. No questionnaire, screening output,
student identity, counseling record or conversation history automatically sent or stored.
Guards reject obvious sensitive/clinical inputs, common document injection patterns and
unsafe output claims; references stay untrusted quoted data beneath fixed policy.
Provider failure gives an explicit safe response. Invalid/unsafe/missing-citation model output
falls back to a cited extract when retrieved KB exists. Assistant route excludes screening
context and persists no chat content; guards are not a complete production safety guarantee.

## Actual validation

Windows CPython3.12.13 dan pinned Python dependencies; UI memakai aset statis yang dibundel.

| Check | Result |
|---|---|
| Baseline before moves | 42 passed in15.52s |
| Migrated baseline before extensions | 42 passed in14.84s |
| Final unit/integration suite | **84 passed in16.82s** |
| Ruff lint | All checks passed |
| Ruff formatting | Passed |
| run.py --smoke-test | PASS startup,4 public routes, auth and CSRF rejection |
| uv pip check | All33 installed packages compatible |
| Static UI assets | Tracked and served by Flask |
| Documentation links | All43 relative Markdown links resolve |
| Index command, disabled | Expected refusal, exit1; no index created |
| Index command, enabled but empty KB | Expected refusal, exit1; no index created |

New tests cover concurrent model-load reuse across app factories, single-server static paths,
screening isolation even with malformed enabled LLM settings, provider request/error contracts,
default-off flags, no sensitive calls, review/privacy validation, chunk/retrieval/storage,
replaceable embedder, weak retrieval, citation failures and common unsafe claims/injection.
Provider tests use in-memory HTTP fakes; example URLs/documents exist only in fixtures.

Browser/full mobile testing remains TODO (previous Chrome MCP profile mkdir EPERM).
No remote CI, Linux or live provider execution claimed. No classification scores, final
model evaluation, fairness audit or clinical validity claimed from these infrastructure tests.

## Migration evidence and remaining work

[Plan](ARCHITECTURE.md), [move manifest](references/migration-manifest.json),
[complete current tree](directory-tree.txt), [owned backlog](TASKS.md).
Manifest preserves first-stage pre-move hashes and final destinations; intentional code/doc
edits produce different final hashes. Obsolete empty package markers are identified.
Original README setup content retained in guides/development.md; root README now navigation.
Module6 extracted text/checksum added to references. Privacy guide overrides raw-log example.

Annisa: generator800 seed2, validation/EDA, actual reviewed public KB later.
Firdaus: CV/training/improvements/threshold/final evaluation/export, later provider/retrieval study.
Fajar: final model integration, UI/browser checks, contacts/auth/retention; assistant route only later.
Najla: fairness L/P+n, k-anonymity/UU PDP, six final-model cases, Module6 screenshots,
broader multilingual assistant safety and factual-source review.
Salman: lecturer confirmations ADR-01/02/03, contract review and release coordination.
All five: real commits/logbooks/docs/presentation contributions, L1â€“L7 academic package.

