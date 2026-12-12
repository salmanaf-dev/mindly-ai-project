# Model Engineer — Firdaus Saputra

## Tanggung jawab dan kontrak

Model Engineer mengerjakan ME-01 sampai ME-07: training/CV, perbaikan,
threshold OOF, ekspor artefak, evaluasi final, dan analisis kesalahan. Kontrak
fitur berada di `shared/features.py`: delapan fitur berurutan
`semester`, `beban_sks`, `jam_tidur`, `jam_kerja`, `jam_layar`,
`olahraga_per_minggu`, `dukungan_sosial`, `ipk`; label berurutan `rendah`,
`sedang`, `tinggi`. ID responden dan `jenis_kelamin` bukan fitur model.

Data eksperimen bersifat sintetis. Sistem hanya dapat membantu konselor
memprioritaskan penawaran dukungan dengan tinjauan manusia; sistem bukan alat
diagnosis, bukan dasar keputusan akademik, dan belum terbukti untuk penggunaan
klinis atau dunia nyata.

## Status ME-01 sampai ME-07

Artefak eksperimen ME-01 sampai ME-06 berada di `reports/model/experiments/`;
laporan naratif ME-07 berada di `reports/model/`.

| Task | Status, hasil, dan batas |
| --- | --- |
| ME-01/02 | **Selesai.** Split stratified 80/20 seed 42; CV stratified 5-fold hanya pada 640 baris training. Logistic Regression menjadi baseline sementara dari CV: mean-fold Macro F1 `0.709493`, mean-fold recall tinggi `0.789333`; OOF Macro F1 `0.709996`, recall tinggi `0.788618`. Lihat `hasil_cv.csv`, `hasil_cv_oof.json`, dan `hasil_cv_run.json`. |
| ME-03 | **Selesai.** Class weight dan nested GridSearchCV dibandingkan pada fold yang sama. GridSearchCV mendapat mean-fold Macro F1 `0.710085`, selisih `+0.000592` dari baseline; recall tinggi tetap `0.789333`. Selisih Macro F1 kecil dan tidak menaikkan recall; ini bukan peningkatan praktis yang telah dibuktikan. Lihat `hasil_perbaikan.csv` dan artefak run terkait. |
| ME-04 | **Selesai.** Analisis threshold memakai OOF training. Threshold `0.35` adalah kandidat eksploratif: Macro F1 `0.681149`, recall tinggi `0.878049`, precision tinggi `0.577540`, tinggi→rendah `1`, tinggi→sedang `14`. Argmax/1.0: `0.710511`, `0.788618`, `0.655405`, `1`, `25`. Threshold dipilih dan diringkas pada OOF yang sama sehingga bias seleksi berlaku; threshold `0.35` bukan default final. Lihat `hasil_threshold_comparison.csv` dan `hasil_threshold_run.json`. |
| ME-05 | **Selesai.** `export_model` menulis bundle melalui staging, memvalidasi loader/checksum dan parity pada fixture sintetis sebelum publikasi. Metadata kini merujuk ke keputusan final ME-06; SHA model tetap cocok. `model.joblib` dan `metadata.json` dikecualikan Git oleh `.gitignore`, jadi distribusi lokal harus disepakati terpisah. |
| ME-06 | **Selesai.** Kandidat final dibekukan sebelum evaluasi: `StandardScaler` + Logistic Regression (`C=1.0`, `class_weight="balanced"`, `max_iter=1000`), argmax (`high_risk_threshold=1.0`). Holdout 160 sampel dievaluasi satu kali. Macro F1 `0.709389`; recall tinggi `0.774194`, belum mencapai target `0.80`; precision tinggi `0.615385`; tinggi→rendah `0`, tinggi→sedang `7`. Confusion matrix rendah/sedang/tinggi: `[[55,12,0],[11,36,15],[0,7,24]]`. Lihat `hasil_evaluasi_final.json` dan `hasil_evaluasi_final_run.json`; jangan jalankan evaluasi ulang. |
| ME-07 | **Selesai pada scope Model Engineer.** Analisis memakai confusion matrix dan metrik agregat ME-06 tersimpan serta OOF training ME-04. Pasangan salah holdout terbanyak rendah↔sedang `23`, lalu sedang↔tinggi `22`; kesalahan tinggi→sedang `7`, tinggi→rendah `0`, sedang→tinggi `15`. Profil fitur per sampel holdout tidak tersedia dan tidak dibuka kembali. Profil OOF bersifat deskriptif pada data sintetis, bukan sebab atau bukti generalisasi. Lihat `reports/model/analisis_error_me07.md` dan artefak `hasil_analisis_error_me07*`. |

Model card dan audit fairness berada pada tanggung jawab QA/Ethics; jangan mengedit
bagian milik QA tanpa koordinasi dengan pemiliknya.

## Lingkungan dan perintah yang diverifikasi

Environment cleanup yang dipakai adalah `.venv` pada CPython `3.12.10`, dengan
scikit-learn `1.9.1`, Flask `3.1.3`, Flask-WTF `1.3.0`, pytest `9.2.0`, dan Ruff
`0.17.6`. Ada perbedaan yang perlu diselaraskan pemilik dependency: komentar di
`requirements.txt` menyebut CPython `3.12.13`, sedangkan interpreter `.venv` yang
terverifikasi adalah `3.12.10`.

Perintah pemeriksaan dari root repository:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe run.py --smoke-test
```

Hasil terakhir yang tercatat: pytest kanonis **141 passed**. Run tersebut terjadi
sebelum formatting-only pada modul ML, dan tes tidak diulang setelahnya. Smoke test
resmi lulus untuk startup, rute publik, otorisasi, dan penolakan request tidak valid;
ini bukan browser E2E atau bukti POST valid dengan model aktual.

Pada pemeriksaan Ruff terakhir, file Model Engineer `ai/ml/models.py`,
`ai/ml/predict.py`, `ai/ml/improve.py`, dan `ai/ml/train.py` lulus lint dan format
terarah. Pemeriksaan seluruh repo belum lulus: lint melaporkan B904 pada
`ai/ml/evaluate.py` dan F811 pada `tests/test_model.py`; format check masih menandai
lima file, termasuk file `data/` dan `tests/` yang bukan ownership Model Engineer.
Temuan lint/format tersebut dibiarkan untuk ditinjau pemilik masing-masing.

`python -m ai.ml.train` adalah entry point training ME-01/02 dan menulis hasil
eksperimen default; jangan jalankan hanya untuk memeriksa aplikasi atau menimpa
laporan tersimpan. Modul ME-03/04/05/06/07 menyediakan fungsi Python, bukan CLI
reproduksi tunggal. `run_final_evaluation` adalah proses final satu kali dan tidak
boleh dijalankan ulang. `export_baseline_candidate_from_oof` adalah helper ekspor
sebelum finalisasi yang melakukan `fit` dan masih membentuk metadata provisional;
jangan jalankan terhadap artefak final tanpa perubahan desain dan persetujuan yang
sesuai.

## Batas integrasi dan penggunaan

Loader memvalidasi artefak lokal tepercaya; model tidak dilatih saat startup atau
request. Smoke test menguji startup dan rute dasar. Audit kode mengonfirmasi form
screening terhubung ke route/service dan template hasil, tetapi POST valid dengan
model aktual serta browser E2E belum diverifikasi. Karena itu aplikasi belum dapat
disebut siap produksi atau lolos end-to-end.

Holdout ME-06 tetap hasil satu kali yang tersimpan; OOF ME-04 hanya data training.
Data sintetis, satu split holdout, threshold eksploratif yang dipilih pada OOF yang
sama, dan belum adanya validasi klinis membatasi interpretasi. False negative dapat
menunda tawaran dukungan; false positive menambah beban tinjauan. Semua keluaran
memerlukan penilaian konselor, tidak boleh dipakai untuk diagnosis atau keputusan
akademik.
