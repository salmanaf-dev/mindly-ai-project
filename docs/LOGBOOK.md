# L3 Logbook kegiatan

Rekap ini memakai commit yang ada di riwayat Git. Kegiatan tanpa bukti commit, termasuk
slide atau bagian bicara, ditandai belum tercatat; tidak diisi dengan dugaan.

| Tanggal WIB | Anggota | Task/progres | Pekerjaan tercatat | Bukti commit |
|---|---|---|---|---|
| 5–14 Desember 2026 | Muhammad Salman Alfarisi | Inisialisasi/kontrak, integrasi chatbot, operasional aplikasi | Menyiapkan struktur proyek dan workflow; menyelaraskan kontrak; mengaktifkan chatbot RAG/LLM dengan guardrail; menambahkan konfigurasi `MINDLY_PORT`. | [`45ed8f7`](https://github.com/salmanaf-dev/mindly-ai-project/commit/45ed8f7), [`4c1b5e1`](https://github.com/salmanaf-dev/mindly-ai-project/commit/4c1b5e1), [`27619c8`](https://github.com/salmanaf-dev/mindly-ai-project/commit/27619c8), [`cff4431`](https://github.com/salmanaf-dev/mindly-ai-project/commit/cff4431) |
| 6–13 Desember 2026 | Annisa Apriliyanty Balqis | DE-01, DE-02, DE-03; KB publik | Membuat dataset sintetis, validasi dan EDA; menambah sumber KB FAQ, kesejahteraan mental, dukungan mahasiswa, dan layanan konseling UNP. | [`ec9c080`](https://github.com/salmanaf-dev/mindly-ai-project/commit/ec9c080), [`d86b353`](https://github.com/salmanaf-dev/mindly-ai-project/commit/d86b353), [`4bb2cec`](https://github.com/salmanaf-dev/mindly-ai-project/commit/4bb2cec), [`c220cce`](https://github.com/salmanaf-dev/mindly-ai-project/commit/c220cce) |
| 6–13 Desember 2026 | Firdaus Saputra | ME-01 s.d. ME-07; indeks RAG | Menyelesaikan pipeline eksperimen/evaluasi model dan visualisasi; menghasilkan indeks knowledge base lokal. | [`65e620d`](https://github.com/salmanaf-dev/mindly-ai-project/commit/65e620d), [`928a00a`](https://github.com/salmanaf-dev/mindly-ai-project/commit/928a00a), [`9a69b7f`](https://github.com/salmanaf-dev/mindly-ai-project/commit/9a69b7f) |
| 6–13 Desember 2026 | Fajar Rizky Kurniawan | AE-01; aplikasi konselor/chatbot | Mengerjakan UI screening tiga langkah, autentikasi multi-konselor dan halaman prioritas, serta quick prompt dan fallback RAG chatbot. | [`a2914a0`](https://github.com/salmanaf-dev/mindly-ai-project/commit/a2914a0), [`e644e93`](https://github.com/salmanaf-dev/mindly-ai-project/commit/e644e93), [`607461a`](https://github.com/salmanaf-dev/mindly-ai-project/commit/607461a) |
| 6–14 Desember 2026 | Najla Mutiara Thamrin | QA-01 s.d. QA-04 | Menambah audit fairness dan dokumen etika; mencatat hasil QA; menyusun checklist serta bukti screenshot pengujian. | [`a456405`](https://github.com/salmanaf-dev/mindly-ai-project/commit/a456405), [`c793ad6`](https://github.com/salmanaf-dev/mindly-ai-project/commit/c793ad6), [`89815d5`](https://github.com/salmanaf-dev/mindly-ai-project/commit/89815d5) |


---

# Kontribusi anggota — bukti Git

| Anggota | Kode/task | Commit/PR asli | Dokumentasi | Logbook | Slide/bagian bicara |
|---|---|---|---|---|---|
| Muhammad Salman Alfarisi | Struktur proyek, kontrak, chatbot, konfigurasi runtime | `45ed8f7`, `4c1b5e1`, `27619c8`, `cff4431` | `docs/API.md`, `docs/ARCHITECTURE.md`, panduan asisten/development | Rekap 5–14 Desember di atas | Belum tercatat di Git |
| Annisa Apriliyanty Balqis | DE-01–03, KB publik | `ec9c080`, `d86b353`, `4bb2cec`, `c220cce` | `data/README.md`, dokumen KB | Rekap 6–13 Desember di atas | Belum tercatat di Git |
| Firdaus Saputra | ME-01–07, visualisasi, indeks RAG | `65e620d`, `928a00a`, `9a69b7f` | laporan eksperimen dan model card terkait | Bagian Model Engineer di bawah | Belum tercatat di Git |
| Fajar Rizky Kurniawan | AE-01, UI, konselor, chatbot | `a2914a0`, `e644e93`, `607461a` | template, aset, dan skrip aplikasi terkait | Rekap 6–13 Desember di atas | Belum tercatat di Git |
| Najla Mutiara Thamrin | QA-01–04, etika, bukti uji | `a456405`, `c793ad6`, `89815d5` | `docs/ETHICS.md`, laporan QA/etika | Bagian QA & Ethics di bawah | Belum tercatat di Git |

Bootstrap atau checkpoint otomatis tidak dihitung sebagai kontribusi anggota. Ringkasan ini
menunjukkan bukti teknis; kelengkapan slide dan bagian bicara perlu diisi setelah bukti tersedia.


---

# Progres Model Engineer

## ME-01 — split training dan fit kandidat

- **Tanggal WIB:** 6 Desember 2026
- `ai/ml/train.py` memakai validator dan `split_dataset` yang sudah ada. Skrip mencatat split dan ID eksperimen, menjalankan perbandingan kandidat pada fold training, lalu melatih kandidat terpilih dengan 640 baris training.
- Sebanyak 160 baris holdout tetap di luar CV, fit, tuning, dan pemilihan threshold. Split stratified 80/20 memakai seed 42; run tercatat sebagai `ME-01-ME-02-2026-12-06` di [`hasil_cv_run.json`](../reports/model/experiments/hasil_cv_run.json).
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **52 passed**. **Status: selesai.**

## ME-02 — perbandingan Stratified 5-Fold CV

- **Tanggal WIB:** 6 Desember 2026
- Empat factory yang sudah tersedia dibandingkan hanya dengan data training. Laporan mencatat hasil tiap fold dan prediksi OOF (prediksi untuk baris yang tidak dipakai melatih model fold tersebut), confusion matrix rendah/sedang/tinggi, ROC-AUC OVR macro, kesalahan tinggi→rendah, serta diagnosis fitting. Hasilnya ada di [`hasil_cv.csv`](../reports/model/experiments/hasil_cv.csv) dan [`hasil_cv_oof.json`](../reports/model/experiments/hasil_cv_oof.json).
- **Hasil aktual:** Dummy Macro F1 CV `0.1968` / mean recall tinggi `0.0000`; Logistic Regression `0.7095` / `0.7893` (OOF recall `0.7886`); Random Forest `0.6596` / `0.6910` (OOF `0.6911`); MLP `0.6939` / `0.6750` (OOF `0.6748`). Logistic Regression menjadi kandidat sementara berdasarkan CV training.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **52 passed**. Eksperimen empat kandidat berakhir dengan exit code 0. **Status: selesai.**

## File pada progres ini

- Diubah: `ai/ml/train.py`, `tests/test_model.py`, dan `docs/LOGBOOK.md`.
- Dibuat/diperbarui dari eksperimen: `reports/model/experiments/hasil_cv.csv`, `hasil_cv_oof.json`, dan `hasil_cv_run.json`.
- Tidak ada artefak model diekspor; pemilihan dan evaluasi holdout final tetap untuk pekerjaan berikutnya.
- Tidak ada commit atau push.

## ME-03 — perbandingan strategi peningkatan Logistic Regression

- **Tanggal WIB:** 6 Desember 2026
- `ai/ml/improve.py` memakai kembali baseline ME-02 untuk membandingkan dua class weight dan tuning `C` dengan nested GridSearchCV. Semua strategi memakai outer fold yang sama; pencarian parameter hanya melihat training fold.
- **Hasil aktual:** baseline Macro F1 CV `0.709493`, mean recall tinggi `0.789333`; tanpa bobot `0.696662 / 0.625000`; bobot tinggi=2 `0.705818 / 0.781333`; GridSearchCV `0.710085 / 0.789333`. Setiap strategi mencatat satu kesalahan tinggi→rendah pada OOF. GridSearchCV unggul `0.000592` Macro F1, dengan recall tinggi tetap sama; precision tinggi turun `0.659864→0.655405` dan F1 tinggi `0.718519→0.715867`. Selisih Macro F1 kecil dan tidak memperbaiki recall.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **53 passed**; `git diff --check` lulus.
- **Bukti:** `reports/model/experiments/hasil_perbaikan.csv`, `hasil_perbaikan_oof.json`, dan `hasil_perbaikan_run.json` (run `ME-03-2026-12-06`).
- **Status:** selesai; strategi dan trade-off CV tercatat. Holdout tidak digunakan.
- **File:** `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`, dan tiga laporan eksperimen di `reports/model/experiments/`.

## Audit ME-03 — koreksi ketersediaan metrik baseline

- **Tanggal WIB:** 6 Desember 2026
- Nilai tinggi→rendah per fold yang memang tidak tersedia pada baseline ME-02 kini disimpan sebagai null, bukan nol. Jumlah OOF agregat tetap 1. Validasi juga mengikat ukuran dan split, fitur, kelas, ID eksperimen, serta SHA-256 fitur dan label training beserta indeksnya.
- Fingerprint `30f6cf1c…a4165883` dihitung dari split seed 42 pada CSV sintetis yang tersedia. Jumlah 640 baris dan dukungan tiap kelas cocok dengan baseline; model tidak di-fit ulang. Metrik OOF baseline yang dipakai ME-03 tidak berubah. OOF JSON juga tetap sama; koreksi menyentuh sel per-fold yang tidak tersedia dan metadata fingerprint.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **53 passed**. Pemeriksaan laporan/fingerprint read-only dan `git diff --check` lulus. **Status: koreksi selesai.**
- **File:** `ai/ml/train.py`, `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`, `hasil_perbaikan.csv`, `hasil_cv_run.json`, dan `hasil_perbaikan_run.json`.

## ME-04 — analisis threshold berbasis OOF training

- **Tanggal WIB:** 6 Desember 2026
- `ai/ml/improve.py` menghasilkan prediksi OOF untuk semua 640 baris training dengan outer Stratified 5-Fold. OOF berarti tiap baris diprediksi oleh model yang tidak dilatih memakai baris itu. Di setiap outer fold, GridSearchCV 5-fold memilih `C` hanya dari bagian training fold. Probabilitas dipetakan ke kelas rendah/sedang/tinggi. Sesuai aturan inferensi, `p_tinggi >= threshold` menghasilkan prediksi tinggi; jika tidak, sistem memakai argmax. Kandidat yang diuji mencakup argmax (1.0) dan threshold 0.95 sampai 0.20.
- **Hasil OOF:** argmax/threshold 1.00 memberi Macro F1 `0.710511`, recall tinggi `0.788618`, precision tinggi `0.655405`, tinggi→rendah `1`, tinggi→sedang `25`, dan 148 prediksi tinggi dari 640. Aturan seleksi memilih Macro F1 tertinggi di antara threshold dengan recall tinggi ≥0.80; seri dipecahkan dengan precision tinggi, lalu threshold lebih besar. Dengan aturan itu threshold terpilih `0.35`: Macro F1 `0.681149`, recall tinggi `0.878049`, precision tinggi `0.577540`, tinggi→rendah `1`, tinggi→sedang `14`, dan 187 prediksi tinggi. False positive tinggi dari rendah/sedang berubah dari `2/49` menjadi `3/76`.
- Recall agregat naik `0.089431` dan tinggi→sedang turun 11 kasus, tetapi Macro F1 turun `0.029361`, precision tinggi turun `0.077865`, dan tinggi→rendah tetap 1. Macro F1 threshold 0.35 hanya `0.000022` di atas 0.40. Di antara fold, recall threshold 0.35 berkisar `0.76–0.9583`, Macro F1 `0.6522–0.7117`, dan target recall tidak tercapai pada fold 4. Karena threshold dipilih dan dinilai pada OOF yang sama, hasilnya eksploratif dan bukan ukuran generalisasi.
- **Identitas/metode:** fingerprint training `30f6cf1c…a4165883` sama dengan ME-02/03; 640 baris training, split stratified 80/20 seed 42, outer/inner CV 5-fold seed 42, `class_weight=balanced`, grid `C=[0.1,0.5,1,2,5]`. Nilai C outer fold: `1.0, 0.1, 1.0, 0.5, 1.0`. Manifest mencatat urutan kelas, bias seleksi OOF, dan bahwa holdout tidak diberikan ke fungsi ME-04.
- **Artefak eksperimen baru:** [`hasil_threshold_comparison.csv`](../reports/model/experiments/hasil_threshold_comparison.csv), [`hasil_threshold_oof.json`](../reports/model/experiments/hasil_threshold_oof.json), [`hasil_threshold_oof_predictions.csv`](../reports/model/experiments/hasil_threshold_oof_predictions.csv), dan [`hasil_threshold_run.json`](../reports/model/experiments/hasil_threshold_run.json). CSV OOF menyimpan indeks baris sumber, fold, label aktual, tiga probabilitas, dan `C` terpilih; tidak menyalin fitur maupun kolom identitas.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **55 passed**. OOF memuat 640/640 baris tepat sekali (128 tiap fold), dengan probabilitas lengkap yang jumlahnya satu; `git diff --check` lulus.
- **Status:** selesai. Threshold 0.35 tetap kandidat eksploratif, bukan default final. ME-04 tidak mengekspor model atau mengubah integrasi Flask.
- **File:** diubah `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`; dibuat empat laporan ME-04 pada `reports/model/experiments/`. Tidak ada commit atau push.

## ME-05 — ekspor kandidat, reload parity, dan model card

- **Tanggal WIB:** 6 Desember 2026
- Kandidat sementara berasal dari factory ME-01/02: `StandardScaler` + `LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000)`. Kandidat belum final saat itu. Threshold `1.0` mempertahankan argmax; `0.35` tetap eksploratif.
- Kandidat dilatih sekali pada 640 baris training. Indeks training diambil dari OOF ME-04; CSV hanya membaca indeks tersebut beserta kolom fitur dan label yang diperlukan. Fingerprint cocok dengan ME-01/02 dan ME-04 (`30f6cf1c…a4165883`). Model dan metadata tidak menyimpan data responden atau fitur/label holdout.
- **Ekspor dan pemeriksaan muat ulang:** model serta metadata ditulis ke staging, checksum model dicatat, lalu loader memvalidasi artefak dan hasil prediksi sebelum/sesudah muat ulang dibandingkan. Jika publikasi biasa gagal, direktori cadangan dipulihkan. Pada Windows, dua file kontrak tidak bisa dipromosikan sebagai satu operasi atomik: proses yang terhenti paksa di antara dua rename dapat membuat path kanonis sementara tidak tersedia. Karena itu atomicity saat crash paksa tidak diklaim.
- Metadata mencatat delapan fitur dan urutannya, `classes_`, konfigurasi dan preprocessing, seed, split/CV, jumlah baris, fingerprint, referensi eksperimen, threshold dan status kandidat, serta SHA-256 model. Tiga fixture sintetis menghasilkan label dan urutan kelas yang sama setelah reload; probabilitas sama pada toleransi `rtol/atol=1e-12`, dengan selisih maksimum `0.0`. Loader `predict.py` memeriksa checksum jika metadata menyediakannya.
- Model card diperbarui untuk menjelaskan tujuan penggunaan, batas bukan diagnosis/keputusan akademik, data sintetis, hasil CV ME-02/03, trade-off threshold ME-04, bias seleksi OOF, risiko kesalahan, tinjauan konselor, dan status holdout yang saat itu belum dievaluasi. Tidak ada klaim klinis, fairness, atau hasil final.
- **Tes:** tujuh tes ekspor/parity/rollback/metadata/model card — **7 passed**; `tests/test_model.py` dan `tests/test_data.py` — **62 passed**. `git diff --check` diperiksa setelah dokumentasi diperbarui. **Status: selesai dan kompatibel dengan loader/inferensi.** Kandidat final masih menunggu ME-06.
- **File:** diubah `ai/ml/models.py`, `ai/ml/predict.py`, `tests/test_model.py`, `reports/model/model_card.md`, dan `docs/LOGBOOK.md`; artefak tepercaya `ai/ml/artifacts/model.joblib` dan `metadata.json` tersedia untuk dipakai bersama tim.

## ME-06 — evaluasi final holdout satu kali

- **Tanggal WIB:** 6 Desember 2026
- Kandidat dibekukan sebelum holdout: Logistic Regression `C=1.0`, `class_weight=balanced`, `StandardScaler`, `max_iter=1000`, argmax (`high_risk_threshold=1.0`). Threshold `0.35` tidak dipakai. Checksum kandidat dan fingerprint training cocok dengan ME-05 serta ME-01/02/04.
- Snapshot disimpan di luar repo pada `C:\Users\user\AppData\Local\Temp\me06_safety_tugas-akhir-ai-k2_a4ea893c06144ceabdb51a0e0ade61dc`. Split stratified 80/20 memakai seed 42; indeks training OOF ME-04 dipakai untuk menentukan komplemen 160 dari 800 baris. Hanya delapan fitur dan label yang diperlukan dibaca. Run marker mencegah evaluasi kedua.
- **Hasil aktual:** 160 sampel; accuracy `0.718750`; Macro F1 `0.709389`; macro precision/recall `0.701088/0.725245`; recall/precision/F1 tinggi `0.774194/0.615385/0.685714`; ROC-AUC OVR macro `0.882250`. Target recall tinggi `0.80` belum tercapai.
- **Confusion matrix** (baris aktual, kolom prediksi rendah/sedang/tinggi): `[[55,12,0],[11,36,15],[0,7,24]]`. Support aktual `67/62/31`, prediksi `66/55/39`; tinggi→rendah `0`, tinggi→sedang `7`, false positive tinggi dari rendah/sedang `0/15`. Semua metrik berasal dari prediksi holdout yang sama.
- Laporan [`hasil_evaluasi_final.json`](../reports/model/experiments/hasil_evaluasi_final.json) memuat metrik dan classification report. [`hasil_evaluasi_final_run.json`](../reports/model/experiments/hasil_evaluasi_final_run.json) mencatat kandidat, split, fingerprint, hash indeks holdout, dan status run satu kali. Keduanya tidak menyimpan fitur atau prediksi per responden.
- Model card memuat hasil final, matriks, target recall yang belum tercapai, risiko false positive/negative, keterbatasan data sintetis/fairness, dan larangan diagnosis atau keputusan akademik. Threshold `0.35` tetap eksploratif dan bias seleksi OOF; hasil ini tidak membuktikan kinerja dunia nyata.
- **Tes/validasi:** sebelum holdout, `tests/test_model.py` dan `tests/test_data.py` — **66 passed** pada fixture; tes mencakup metrik, pembacaan partisi, dan guard untuk menolak run kedua. Pemeriksaan awal mencakup hash artefak, konfigurasi, kelas/fitur, fingerprint, ukuran split, dan 640 indeks training unik.
- **Status: selesai.** Holdout dibaca terbatas pada 160 baris, diprediksi dan dievaluasi satu kali; tidak ada tuning atau perubahan kandidat. ME-07 menjadi tahap berikutnya.
- **File:** diubah `ai/ml/evaluate.py`, `tests/test_model.py`, `reports/model/model_card.md`, `docs/LOGBOOK.md`; dibuat dua laporan ME-06 pada `reports/model/experiments/`. Snapshot eksternal menyimpan file yang terdampak/artefak ME-05, status Git awal, dan checksum awal; belum dihapus.

## ME-07 — analisis kesalahan

- **Tanggal WIB:** 6 Desember 2026
- Backlog ME-07 meminta `analyze_errors` di `ai/ml/evaluate.py` untuk merangkum pasangan salah prediksi dan profil fitur kasus tinggi yang terlewat, tanpa identitas. Analisis training memakai probabilitas serta indeks OOF ME-04 tersimpan. Fitur pada indeks itu dicocokkan lagi dengan label dan fingerprint ME-01/02. Matriks OOF argmax dihitung dari probabilitas tersimpan dan dicocokkan dengan hasil threshold 1.0 ME-04. Karena ME-04 memilih `C` di tiap outer fold (`1.0, 0.1, 1.0, 0.5, 1.0`), profil OOF bukan hasil satu model final `C=1.0`. Statistik grup dengan kurang dari lima baris disupresi.
- Untuk holdout, ME-07 hanya memakai confusion matrix dan metrik agregat ME-06 yang tersimpan. Kesesuaian Macro F1, recall/precision tinggi, support, distribusi prediksi, false positive tinggi, dan arah kesalahan diperiksa terhadap matriks. Data holdout mentah tidak dibuka ulang; profil fitur per baris holdout memang tidak tersedia.
- **Temuan holdout:** pasangan salah dua arah terbanyak adalah rendah↔sedang (`23`), lalu sedang↔tinggi (`22`). Ada 7 kesalahan tinggi→sedang, 0 tinggi→rendah, dan 15 sedang→tinggi. Macro F1 `0.709389`, recall tinggi `0.774194` (di bawah target `0.80`), dan precision tinggi `0.615385`.
- **Temuan OOF training:** matriks `[[214,52,2],[54,146,49],[1,25,97]]`; pasangan rendah↔sedang `106` dan sedang↔tinggi `74`. Ada 25 kesalahan tinggi→sedang dan 1 tinggi→rendah; profil satu kasus itu disupresi. Pada OOF, kasus tinggi→sedang memiliki probabilitas kelas benar dan margin top-two rata-rata lebih rendah daripada kasus tinggi yang benar. Ini deskripsi ketidakpastian skor, bukan bukti penyebab atau overlap pada mahasiswa nyata. Perbedaan fitur juga tidak menunjukkan sebab-akibat.
- Data sintetis ini tidak membuktikan validitas klinis, fairness, atau generalisasi. Hasil model hanya dapat membantu konselor memprioritaskan tawaran dukungan dengan tinjauan manusia. False positive menambah beban tindak lanjut; false negative dapat menunda dukungan. Model bukan alat diagnosis atau dasar keputusan akademik.
- **Artefak dan laporan:** [`analisis_error_me07.md`](../reports/model/analisis_error_me07.md), [`hasil_analisis_error_me07.json`](../reports/model/experiments/hasil_analisis_error_me07.json), [`hasil_analisis_error_pairs_me07.csv`](../reports/model/experiments/hasil_analisis_error_pairs_me07.csv), dan [`hasil_analisis_error_profiles_me07.csv`](../reports/model/experiments/hasil_analisis_error_profiles_me07.csv).
- **Tes/validasi:** tes confusion matrix, arah kesalahan, profil kecil, dan schema — **5 passed**; alur OOF tersimpan plus agregat ME-06 tanpa evaluasi ulang — **1 passed**; tes regresi model/data — **68 passed, 4 deselected**. Empat tes ekspor ME-05 tidak dihitung lulus: sandbox menolak penulisan ke staging tersembunyi `.model-export-stage-*`. Full suite pada percobaan itu menghasilkan **68 passed, 4 failed, 4 error** karena batas akses tersebut. `py_compile` dan `git diff --check` juga diperiksa.
- Snapshot sebelum perubahan disimpan di luar repo pada `C:\Users\user\AppData\Local\Temp\me07_safety_tugas-akhir-ai-k2_966f61f435b241abb28625a73ee84aa0` dan belum dihapus. Model, metadata final, dan hasil ME-06 tetap sama. **Status: ME-07 selesai pada scope Model Engineer.** Tidak ada evaluasi holdout ulang atau fit/tuning/pemilihan threshold baru.
- **File ME-07:** diubah `ai/ml/evaluate.py`, `tests/test_model.py`, `docs/LOGBOOK.md`; dibuat satu laporan Markdown dan tiga artefak ME-07 pada `reports/model/`.

## Final cleanup Model Engineer — Tahap 2–7

- **Tanggal WIB:** 6 Desember 2026. Bagian ini mencatat cleanup yang memang dilakukan saat itu; hasil eksperimen ME-01–ME-07 tercatat pada bagian sebelumnya.
- **Environment dan pytest kanonis:** environment `.venv` dibuat tanpa mengubah `venv` lama. `python -m pytest -q` menghasilkan **141 passed dalam 13.89s**, tanpa failure, error, warning, atau deselection. Run dilakukan setelah metadata ME-05 diperbarui dan sebelum pemeriksaan format; tes tidak diulang sesudah pemeriksaan tersebut.
- **Metadata ME-05:** metadata lokal diperbarui secara atomik dari run ME-01/02 dan ME-06. Isinya menandai `selected_model=LogReg`, status final, kandidat dibekukan sebelum ME-06, dan referensi ke hasil ME-06. Versi yang dipakai saat evaluasi disimpan pada `evaluated_model_version`. Loader menerima metadata; label, urutan kelas, dan probabilitas cocok pada tiga fixture sintetis (`rtol=atol=1e-12`). Tidak ada training atau evaluasi holdout baru.
- **Ruff dan tes:** pada pemeriksaan awal cleanup, lint terarah untuk `models.py`, `predict.py`, `improve.py`, dan `train.py` lulus. Lint seluruh repo saat itu menemukan B904 di `ai/ml/evaluate.py` dan F811 di `tests/test_model.py`; format check menandai lima file. Kedua temuan lint kemudian diperbaiki secara minimal. Dalam cleanup berikutnya, tes model/data/API/fairness menghasilkan **92 passed**, Ruff lint seluruh repo lulus, dan `git diff --check` lulus. Format massal tidak dijalankan. Hasil 92 tes ini berasal dari cleanup, bukan dari eksperimen ME awal.
- **Smoke dan integrasi:** `python run.py --smoke-test` lulus untuk startup, empat rute publik, otorisasi, dan penolakan POST tanpa CSRF. Pemeriksaan kode mengonfirmasi hubungan form, route, service, dan template hasil. POST valid dengan model lewat aplikasi dan browser E2E belum diverifikasi; kesiapan produksi tidak diklaim.
- **Checksum:** `model.joblib` `608045250a91dc515f45edb6e4dbb91f7f40e2103ac0cc7abbb5622fb6c4e769`, hasil ME-06 `c2b06d1c69a00c434577717c841927bfa432e1264e207f31333e312c9dedac2e`, run ME-06 `88d92d782df80d252c66c1265f16ce13da58fa4b77073964c55ce9c0e7f45acb`, dan OOF ME-04 `03da49fe4d42c3d5f8e92fb6e96536fac7ba147c1f669aebac4f32731473fc61` tidak berubah. Metadata hanya berubah saat pembaruan ME-05.
- Panduan Model Engineer diperbarui dari implementasi dan artefak yang tersedia. `docs/API.md` dan `docs/ARCHITECTURE.md` masih punya TODO lama tentang artefak/ME-05 untuk diselaraskan pemilik kontrak. Model card tetap dikelola QA; bagian QA tidak diubah pada sesi cleanup dokumentasi ini. `.venv` memakai CPython 3.12.10, sedangkan komentar `requirements.txt` menyebut 3.12.13; pemilik dependency perlu menyelaraskan catatan itu.
- **Status Git saat audit cleanup:** branch `model-engineer`, HEAD `17cc23c43655c6439c55345b27cec6c6ac606e60`, belum ada file staged dan belum ada commit/push pada saat itu. `docs/guides/model-engineer.md` dan bagian ini diperbarui; kode, dataset, model, hasil evaluasi, dan OOF tidak diubah pada tahap dokumentasi.

## Commit lokal deliverable ME-01 sampai ME-07

- Setelah audit cleanup, 25 file implementasi, tes, dokumentasi, model card, laporan, dan artefak eksperimen Model Engineer di-commit pada branch `model-engineer` dengan pesan `feat(ml): finalize model engineer ME-01 through ME-07`.
- Commit `65e620d34178adc2ca5159efd8a5cb9e6e652ad5` memiliki parent `17cc23c43655c6439c55345b27cec6c6ac606e60`. Commit tetap lokal dan belum di-push; model serta metadata runtime yang diabaikan Git tidak termasuk.

---

# Progres QA & Ethics

## QA-01 — Audit fairness recall risiko tinggi offline & dokumentasi tata kelola

- **Tanggal WIB:** 7 Desember 2026
- Mengimplementasikan `audit_high_risk_recall(...)` di `ai/ml/evaluate.py` untuk audit *offline* *recall* kelas risiko `"tinggi"` berdasarkan atribut kelompok (`"L"` dan `"P"`), tanpa menjadikan jenis kelamin sebagai fitur atau isian di aplikasi, serta mengembalikan `None` (`undefined_no_positive`) pada kelompok tanpa kasus positif aktual.
- Menambahkan *unit test* pada `tests/test_fairness.py` dan mendokumentasikan tata kelola audit *fairness* *offline* serta *k-anonymity* pada `docs/ETHICS.md`.
- **Tes & lint:** seluruh *suite* pytest lulus (**144 passed**) dan `ruff check .` bersih.
- **Git:** di-*commit* pada *branch* `development` (`89541e0`), di-*rebase* terhadap perubahan terbaru di `origin/development`, lalu di-*push* (`a456405`).
- **Status:** selesai (QA-01); implementasi, pengujian, dan dokumentasi tata kelola selesai; rekap audit angka berbasis prediksi final model serta data gender *offline* dicatat ke `reports/ethics/` saat tersedia.
- **File:** `ai/ml/evaluate.py`, `tests/test_fairness.py`, dan `docs/ETHICS.md`.

## QA-02 — Baseline pengujian, validasi kajian UU PDP, dokumentasi etika/model card, dan draf skenario QA-03/QA-04

- **Tanggal WIB:** 6 Desember 2026
- Menjalankan baseline pengujian (`pytest` — 119 passed), pemeriksaan `ruff check`, serta `python run.py --smoke-test` dan memastikan semuanya lulus.
- *push* pembaruan `docs/ETHICS.md` dan draf `reports/model/model_card.md`, serta menyiapkan draf 6 skenario uji dan rencana *screenshot* untuk QA-03/QA-04 di `reports/testing/qa_checklist_and_scenarios.md`.
- **Status:** selesai (QA-02).
- **File:** `docs/ETHICS.md`, `reports/model/model_card.md`, dan `reports/testing/qa_checklist_and_scenarios.md`.

## QA-03 & QA-04 — Verifikasi fungsional aplikasi, privasi log, & dokumentasi bukti uji

- **Tanggal WIB:** 13 Desember 2026
- **Ringkasan pekerjaan:** Menguji alur *screening* normal (risiko tinggi & rendah), validasi masukan di luar rentang / kosong, verifikasi penyimpanan log di SQLite (`screening_audit` & `counselor_priority`) bebas identitas langsung, serta pengujian akses dan urutan antrean `/prioritas` menggunakan akun konselor (`konselorjiya`) dan penyusunan bukti tangkapan layar data sintetis pada laporan teknis.
- **Cakupan & penyesuaian:** Simulasi *error* `503` manual ditiadakan/tidak dijadikan hambatan rilis, sementara pengujian interaktif *chatbot* / *knowledge base* menyesuaikan tahap kelengkapan *knowledge base* yang masih berjalan.
- **Git:** Di-*commit* dan di-*push* ke *branch* `development` (`c793ad6`).
- **Status:** **FINAL** — Verifikasi aplikasi utama (`QA-03` & `QA-04`) selaras dengan hasil pengujian pada laporan teknis L6 (`Tabel 5.2` dan `Gambar 5.4a`–`5.4f`).
- **File:** `qa_checklist_and_scenarios.md`, `reports/ethics/ethics_and_fairness_audit.md`, dan `Laporan_Teknis_Mindly_Kel02_AI.docx`.
