# L3 Logbook harian — template

Isi saat pekerjaan benar dilakukan. Jangan mengisi tanggal lampau atau commit yang tidak ada.

| Tanggal WIB | Anggota | Task ID | Pekerjaan selesai | Kendala | Rencana berikut | Bukti commit/tautan |
|---|---|---|---|---|---|---|
| TODO | TODO | TODO | TODO | TODO | TODO | TODO |

Semua lima anggota wajib mengisi setiap hari kerja. Status Kanban dan logbook harus konsisten.


---

# Kontribusi anggota — template

| Anggota | Kode/task | Commit/PR asli | Dokumentasi | Logbook | Slide/bagian bicara |
|---|---|---|---|---|---|
| Muhammad Salman Alfarisi | TODO | TODO | TODO | TODO | TODO |
| Annisa Apriliyanty Balqis | TODO | TODO | TODO | TODO | TODO |
| Firdaus Saputra | TODO | TODO | TODO | TODO | TODO |
| Fajar Rizky Kurniawan | TODO | TODO | TODO | TODO | TODO |
| Najla Mutiara Thamrin | TODO | TODO | TODO | TODO | TODO |

Bootstrap dibantu AI bukan bukti kontribusi individu. Isi hanya pekerjaan nyata dengan verifikasi.


---

# Progres Model Engineer

## ME-01 — split training dan fit kandidat

- **Tanggal WIB:** 6 Desember 2026
- **Perubahan:** `ai/ml/train.py` memakai validator dan `split_dataset` yang sudah tersedia, menyimpan informasi split dan ID eksperimen, membandingkan kandidat melalui training folds, lalu fit kandidat terpilih pada 640 baris training. 160 baris holdout tidak diteruskan ke CV, fit akhir, tuning, maupun threshold.
- **Bukti:** run `ME-01-ME-02-2026-12-06`; seed split 42, stratified 80/20. Detail split: [`hasil_cv_run.json`](../reports/model/experiments/hasil_cv_run.json).
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **52 passed**.
- **Status:** Selesai; implementasi dan tes terkait lulus.

## ME-02 — perbandingan Stratified 5-Fold CV

- **Tanggal WIB:** 6 Desember 2026
- **Perubahan:** empat factory yang sudah ada dibandingkan pada training saja. Hasil fold, metrik OOF, confusion matrix berurutan rendah/sedang/tinggi, ROC-AUC OVR macro, jumlah tinggi→rendah, dan diagnosis fitting tersimpan dalam [`hasil_cv.csv`](../reports/model/experiments/hasil_cv.csv) dan [`hasil_cv_oof.json`](../reports/model/experiments/hasil_cv_oof.json).
- **Hasil aktual:** Dummy Macro F1 CV 0.1968 / recall tinggi fold mean 0.0000; Logistic Regression 0.7095 / 0.7893 (OOF 0.7886); Random Forest 0.6596 / 0.6910 (OOF 0.6911); MLP 0.6939 / 0.6750 (OOF 0.6748). Logistic Regression terpilih sementara dari CV training; bukan hasil evaluasi holdout.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **52 passed**; eksperimen empat kandidat selesai dengan exit code 0.
- **Status:** Selesai; implementasi dan eksperimen aktual berhasil.

## File pada progres ini

- Diubah: `ai/ml/train.py`, `tests/test_model.py`, dan `docs/LOGBOOK.md`.
- Dibuat/diperbarui dari eksperimen: `reports/model/experiments/hasil_cv.csv`, `hasil_cv_oof.json`, dan `hasil_cv_run.json`.
- Tidak ada artefak model diekspor; pemilihan dan evaluasi holdout final tetap untuk pekerjaan berikutnya.
- Tidak ada commit atau push.

## ME-03 — perbandingan strategi peningkatan Logistic Regression

- **Tanggal WIB:** 6 Desember 2026
- **Perubahan:** `ai/ml/improve.py` memakai ulang baseline ME-02 dan membandingkan dua konfigurasi class weight serta tuning `C` dengan nested GridSearchCV. Outer folds sama dengan baseline; tuning hanya memakai bagian training di tiap outer fold. Holdout tidak dipakai.
- **Hasil aktual:** baseline Macro F1 CV 0.709493 dan recall tinggi fold mean 0.789333; tanpa bobot 0.696662 / 0.625000; bobot tinggi=2 0.705818 / 0.781333; GridSearchCV 0.710085 / 0.789333. Semua strategi menghasilkan 1 kasus tinggi→rendah pada OOF. GridSearchCV unggul tipis pada metrik utama (+0.000592 Macro F1 terhadap baseline), recall tinggi sama; precision tinggi turun 0.659864→0.655405 dan F1 tinggi 0.718519→0.715867. Kenaikan Macro F1 kecil dan tidak menunjukkan perbaikan recall.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **53 passed**; `git diff --check` lulus.
- **Bukti:** `reports/model/experiments/hasil_perbaikan.csv`, `hasil_perbaikan_oof.json`, dan `hasil_perbaikan_run.json` (run `ME-03-2026-12-06`).
- **Status:** Selesai; strategi dan trade-off CV tercatat. Tidak ada holdout evaluation, threshold selection, atau ekspor model.
- **File:** `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`, dan tiga laporan eksperimen di `reports/model/experiments/`.

## Audit ME-03 — koreksi ketersediaan metrik baseline

- **Tanggal WIB:** 6 Desember 2026
- **Perubahan:** sel tinggi→rendah per-fold pada baris baseline ME-02 yang tidak tersedia kini ditulis null; hitungan OOF agregat tetap 1. Validasi baseline mengikat ukuran/split, fitur, kelas, experiment ID, dan SHA-256 atas fitur+label training terurut beserta indeks baris.
- **Metadata:** fingerprint `30f6cf1c…a4165883` ditambahkan dengan merekonstruksi split seed 42 dari CSV sintetis saat ini. Kecocokan 640 baris dan dukungan kelas diperiksa terhadap baseline; model tidak di-fit ulang.
- **Konsistensi:** Macro F1, recall, dan seluruh metrik OOF baseline ME-02 yang digunakan ME-03 tidak berubah. OOF JSON tetap sama; hanya sel baseline per-fold yang tidak tersedia menjadi null serta metadata fingerprint ditambahkan.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **53 passed**. Pemeriksaan laporan/fingerprint read-only lulus. `git diff --check` dijalankan setelah perubahan dokumentasi.
- **Status:** Koreksi terbatas selesai; tidak ada eksperimen, holdout evaluation, atau pekerjaan ME-04.
- **File:** `ai/ml/train.py`, `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`, `hasil_perbaikan.csv`, `hasil_cv_run.json`, dan `hasil_perbaikan_run.json`.

## ME-04 — analisis threshold berbasis OOF training

- **Tanggal WIB:** 6 Desember 2026
- **Perubahan:** `ai/ml/improve.py` membuat satu probabilitas OOF untuk setiap baris training lewat outer Stratified 5-Fold. Di setiap outer fold, `C` dipilih dengan GridSearchCV Stratified 5-Fold hanya pada bagian training fold; probabilitas dipetakan eksplisit ke rendah/sedang/tinggi. Threshold memakai aturan inferensi kontrak: `p_tinggi >= threshold` mempromosikan ke tinggi, selain itu argmax semua kelas. Kandidat tetap mencakup argmax (threshold 1.0) dan threshold 0.95 sampai 0.20.
- **Hasil aktual OOF:** threshold argmax 1.00 memberi Macro F1 0.710511, recall tinggi 0.788618, precision tinggi 0.655405, tinggi→rendah 1, tinggi→sedang 25, dan prediksi tinggi 148/640. Dengan aturan seleksi yang ditetapkan (Macro F1 tertinggi di antara threshold dengan recall tinggi ≥0.80; tie-break precision tinggi lalu threshold lebih besar), threshold terpilih 0.35: Macro F1 0.681149, recall tinggi 0.878049, precision tinggi 0.577540, tinggi→rendah 1, tinggi→sedang 14, dan prediksi tinggi 187/640. False positive tinggi dari rendah/sedang berubah 2/49 menjadi 3/76.
- **Trade-off dan batas:** recall agregat naik 0.089431 dan tinggi→sedang turun 11 kasus, tetapi Macro F1 turun 0.029361 dan precision tinggi turun 0.077865; kesalahan tinggi→rendah tidak berkurang. Macro F1 threshold 0.35 hanya 0.000022 di atas 0.40 sehingga pilihan numeriknya rapuh. Pada threshold 0.35, recall fold berkisar 0.76–0.9583 dan Macro F1 fold 0.6522–0.7117; target recall tidak tercapai pada fold 4. Threshold dipilih dan diringkas dari OOF yang sama, jadi hasil ini eksploratif dan bukan estimasi generalisasi. Tidak ada holdout/test yang diberikan ke fungsi eksperimen atau digunakan.
- **Identitas/metode:** 640 baris training, SHA-256 `30f6cf1c…a4165883` (sama dengan baseline ME-02/ME-03), split stratified 80/20 seed 42, outer/inner CV 5 fold seed 42, `class_weight=balanced`, grid `C=[0.1,0.5,1,2,5]`. `C` outer folds berturut-turut 1.0, 0.1, 1.0, 0.5, 1.0. Metadata mencatat urutan kelas dan bias seleksi OOF.
- **Artefak eksperimen baru:** [`hasil_threshold_comparison.csv`](../reports/model/experiments/hasil_threshold_comparison.csv), [`hasil_threshold_oof.json`](../reports/model/experiments/hasil_threshold_oof.json), [`hasil_threshold_oof_predictions.csv`](../reports/model/experiments/hasil_threshold_oof_predictions.csv), dan [`hasil_threshold_run.json`](../reports/model/experiments/hasil_threshold_run.json). CSV OOF menyimpan indeks baris sumber, fold, label aktual, tiga probabilitas, dan `C` terpilih; tidak menyalin fitur maupun kolom identitas.
- **Tes:** `tests/test_model.py` dan `tests/test_data.py` — **55 passed**. Pemeriksaan OOF mengonfirmasi 640/640 baris tepat sekali, 128 per fold, probabilitas lengkap dan berjumlah satu. `git diff --check` lulus.
- **Status:** ME-04 selesai dan dilaporkan; threshold 0.35 adalah pilihan eksploratif sesuai aturan seleksi, dengan trade-off performa yang dicatat. Belum mengekspor model, mengubah integrasi Flask, atau memakai holdout.
- **File:** diubah `ai/ml/improve.py`, `tests/test_model.py`, `docs/LOGBOOK.md`; dibuat empat laporan ME-04 pada `reports/model/experiments/`. Tidak ada commit atau push.

## ME-05 — ekspor kandidat, reload parity, dan model card

- **Tanggal WIB:** 6 Desember 2026
- **Keputusan kandidat:** memakai pilihan sementara ME-01/02 yang tercatat: Logistic Regression dari factory (`StandardScaler` + `LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000)`). Metadata menandai kandidat belum final. Threshold `1.0` mempertahankan argmax; threshold `0.35` tetap eksploratif.
- **Training dan data:** kandidat di-fit sekali pada 640 baris training. Indeks dibaca dari OOF ME-04; CSV hanya mem-parsing indeks itu dan kolom fitur+label yang diperlukan, baris lainnya dilewati. Fingerprint hasil cocok dengan ME-01/02 dan ME-04 (`30f6cf1c…a4165883`). Tidak ada data responden, fitur holdout, maupun label holdout dalam model/metadata.
- **Ekspor:** model dan metadata ditulis pada direktori staging terpisah, checksum model dimasukkan ke metadata, lalu loader aplikasi memvalidasi staging dan parity diperiksa sebelum publikasi direktori. Jika terjadi exception saat publikasi biasa, backup direktori lama dipulihkan. Batas atomisitas: dua file kontrak tidak dapat diganti sebagai satu operasi atomik pada filesystem Windows; penghentian paksa tepat di antara rename direktori dapat membuat path kanonis sementara tidak tersedia. Bundle tidak bercampur versi; atomicity bebas crash tidak diklaim.
- **Metadata/parity:** metadata memuat urutan 8 fitur, `classes_`, konfigurasi model dan preprocessing, seed/data seed, split/CV, jumlah baris, fingerprint, eksperimen sumber, threshold sementara, status kandidat, dan SHA-256 model. Tiga fixture fitur sintetis: label dan urutan kelas sama setelah reload; probabilitas sama dengan atol/rtol `1e-12`; beda maksimum aktual `0.0`. Loader `predict.py` memeriksa checksum apabila metadata ekspor menyediakannya.
- **Model card:** diperbarui dengan tujuan penggunaan konselor, batas bukan diagnosis/keputusan akademik, status data sintetis, hasil CV ME-02/ME-03, trade-off threshold ME-04, bias seleksi OOF, risiko false positive/negative, tinjauan konselor, dan keterangan bahwa holdout belum dievaluasi. Tidak ada klaim klinis, fairness, atau hasil final.
- **Tes:** tujuh tes fokus ekspor/parity/rollback/metadata/model card — **7 passed**; `tests/test_model.py` dan `tests/test_data.py` — **62 passed**. `git diff --check` diperiksa setelah perubahan dokumentasi.
- **Status:** ekspor kandidat ME-05 selesai dan kompatibel dengan loader/inferensi kontrak. Kandidat belum final; ME-06 tetap menjadi evaluasi holdout satu kali setelah seleksi dibekukan. Tidak ada perubahan Flask/API, eksperimen CV baru, commit, atau push.
- **File:** diubah `ai/ml/models.py`, `ai/ml/predict.py`, `tests/test_model.py`, `reports/model/model_card.md`, dan `docs/LOGBOOK.md`; dibuat artefak lokal yang diabaikan Git `ai/ml/artifacts/model.joblib` dan `metadata.json`.

## ME-06 — evaluasi final holdout satu kali

- **Tanggal WIB:** 6 Desember 2026
- **Kandidat dibekukan sebelum evaluasi:** Logistic Regression `C=1.0`, `class_weight=balanced`, `StandardScaler`, `max_iter=1000`, argmax (`high_risk_threshold=1.0`). Threshold `0.35` tidak dipakai. Checksum kandidat dan fingerprint training cocok dengan ekspor ME-05 dan ME-01/02/04.
- **Isolasi dan split:** snapshot keselamatan disimpan di luar repo pada `C:\Users\user\AppData\Local\Temp\me06_safety_tugas-akhir-ai-k2_a4ea893c06144ceabdb51a0e0ade61dc`. Indeks training OOF ME-04 menjadi acuan; hanya komplemen 160 dari 800 indeks yang diparsing dari CSV, memakai delapan fitur dan label. Split stratified, test size 0.2, seed 42. Tidak ada fit/tuning/seleksi pada holdout. Run marker mencegah evaluasi ulang.
- **Hasil aktual:** `n=160`; accuracy `0.718750`; Macro F1 `0.709389`; macro precision/recall `0.701088/0.725245`; recall/precision/F1 tinggi `0.774194/0.615385/0.685714`; ROC-AUC OVR macro `0.882250`. Target recall tinggi `0.80` belum tercapai.
- **Confusion matrix** (baris aktual dan kolom prediksi rendah/sedang/tinggi): `[[55,12,0],[11,36,15],[0,7,24]]`. Support aktual `67/62/31`, distribusi prediksi `66/55/39`; tinggi→rendah `0`, tinggi→sedang `7`, false positive tinggi dari rendah/sedang `0/15`. Seluruh skor berasal dari satu prediksi holdout yang sama.
- **Artefak:** `reports/model/experiments/hasil_evaluasi_final.json` (metrik agregat dan classification report) dan `hasil_evaluasi_final_run.json` (kandidat, split, fingerprint, identitas holdout via hash indeks, dan status satu kali). Tidak menyimpan fitur atau prediksi per responden.
- **Dokumentasi dan batas:** model card memuat metrik final, matriks, target yang belum tercapai, risiko false negative/positive, keterbatasan data sintetis/fairness, dan larangan diagnosis/keputusan akademik; hasil tidak membuktikan kinerja dunia nyata. Threshold 0.35 tetap OOF eksploratif dengan bias seleksi.
- **Tes/validasi:** sebelum evaluasi holdout, seluruh `tests/test_model.py` dan `tests/test_data.py` lulus **66 passed** pada fixture; tes mengecek fungsi metrik, parser partisi, dan guard agar run kedua ditolak. Pemeriksaan prasyarat sebelum akses holdout lulus: hash artefak, parameter, kelas/fitur, fingerprint, ukuran split, serta 640 indeks training unik. Pemeriksaan diff akhir dicatat setelah dokumentasi diperbarui.
- **Status:** ME-06 selesai; holdout dibaca terbatas pada 160 baris, diprediksi satu kali, dan dievaluasi satu kali. Tidak ada tuning atau perubahan kandidat. ME-07 belum dikerjakan.
- **File:** diubah `ai/ml/evaluate.py`, `tests/test_model.py`, `reports/model/model_card.md`, `docs/LOGBOOK.md`; dibuat dua laporan ME-06 pada `reports/model/experiments/`. Snapshot eksternal menyimpan file yang terdampak/artefak ME-05, status Git awal, dan checksum awal; belum dihapus.

## ME-07 — analisis kesalahan

- **Tanggal WIB:** 6 Desember 2026
- **Scope backlog:** `ai/ml/evaluate.py analyze_errors` — faktor dan profil missed-high tanpa identitas, dependensi ME-06.
- **Metode dan batas sumber:** fungsi analisis merangkum arah kesalahan dan profil fitur agregat. Profil training memakai probabilitas/indeks OOF ME-04 yang tersimpan; fitur diambil hanya untuk indeks training tersebut, lalu fingerprint dan label dicocokkan dengan artefak ME-01/02. Matriks OOF argmax diturunkan dari probabilitas tersimpan dan dicocokkan dengan threshold 1.0 ME-04. ME-04 memakai `C` per outer fold (1.0, 0.1, 1.0, 0.5, 1.0), jadi profilnya bukan keluaran satu model final `C=1.0`. Grup berukuran <5 disupresi.
- **Holdout:** hanya confusion matrix dan metrik agregat ME-06 tersimpan yang dipakai. Kesesuaian Macro F1, recall/precision tinggi, support, distribusi prediksi, false positive tinggi, dan arah salah tinggi dicocokkan terhadap matriks; tidak membaca ulang holdout mentah, tidak menghitung prediksi holdout, dan tidak menjalankan evaluasi final. Profil fitur per sampel holdout dinyatakan tidak tersedia.
- **Temuan agregat final:** pasangan rendah↔sedang 23 adalah yang paling banyak, diikuti sedang↔tinggi 22. Terdapat tinggi→sedang 7 dan tinggi→rendah 0; sedang→tinggi 15 menjadi false positive tinggi terbanyak. Macro F1 `0.709389`, recall tinggi `0.774194` (belum mencapai target 0.80), dan precision tinggi `0.615385`.
- **Temuan OOF eksploratif:** matriks `[[214,52,2],[54,146,49],[1,25,97]]`; pasangan rendah↔sedang 106 dan sedang↔tinggi 74. Terdapat tinggi→sedang 25 dan tinggi→rendah 1 (profil satu baris disupresi). Pada OOF, kasus tinggi→sedang mempunyai probabilitas kelas benar dan margin top-two rata-rata lebih rendah dibanding tinggi yang benar; ini mendukung catatan ketidakpastian skor secara deskriptif, bukan bukti overlap atau sebab. Perbedaan fitur pada profil OOF juga tidak bersifat kausal.
- **Interpretasi/penggunaan:** data sintetis tidak membuktikan validitas klinis, fairness, atau generalisasi. Hasil tinggi dapat membantu staf memprioritaskan tawaran dukungan dengan tinjauan manusia; false positive dapat menambah beban tindak lanjut dan false negative dapat menunda dukungan. Model bukan alat diagnosis dan bukan dasar keputusan akademik.
- **Artefak dan laporan:** [`analisis_error_me07.md`](../reports/model/analisis_error_me07.md), [`hasil_analisis_error_me07.json`](../reports/model/experiments/hasil_analisis_error_me07.json), [`hasil_analisis_error_pairs_me07.csv`](../reports/model/experiments/hasil_analisis_error_pairs_me07.csv), dan [`hasil_analisis_error_profiles_me07.csv`](../reports/model/experiments/hasil_analisis_error_profiles_me07.csv).
- **Tes/validasi:** tes analisis confusion/direksi/profil kecil dan validasi schema — **5 passed**; tes alur saved OOF + agregat ME-06 tanpa evaluasi ulang — **1 passed**; regresi model/data yang tersisa — **68 passed, 4 deselected**. Empat tes ekspor ME-05 yang dideselect gagal dijalankan penuh di sandbox karena akses tulis ke staging tersembunyi `.model-export-stage-*` ditolak; hasil tidak dianggap lulus. Percobaan seluruh suite mencatat **68 passed, 4 failed, 4 error** karena batas izin staging tersebut. `py_compile` dan `git diff --check` diperiksa setelah perubahan.
- **Keselamatan dan status:** snapshot sebelum perubahan disimpan di luar repo pada `C:\Users\user\AppData\Local\Temp\me07_safety_tugas-akhir-ai-k2_966f61f435b241abb28625a73ee84aa0`; snapshot belum dihapus. Model, metadata final, dan hasil ME-06 tidak diubah. ME-07 selesai pada scope ini; tidak ada evaluasi holdout ulang, training model final, tuning, pemilihan threshold, commit, atau push.
- **File ME-07:** diubah `ai/ml/evaluate.py`, `tests/test_model.py`, `docs/LOGBOOK.md`; dibuat satu laporan Markdown dan tiga artefak ME-07 pada `reports/model/`.

## Final cleanup Model Engineer — Tahap 2–7

- **Tanggal WIB:** 6 Desember 2026. Entri ini mencatat verifikasi cleanup yang benar-benar dijalankan; rincian eksperimen ME-01–ME-07 tetap pada bagian task historis di atas.
- **Environment dan tes:** environment baru `.venv` dibuat tanpa mengubah `venv` lama. Dengan dependency proyek, pytest kanonis `python -m pytest -q` menghasilkan **141 passed dalam 13.89s**, tanpa failure/error/warning/deselection. Tes itu dijalankan setelah pembaruan metadata ME-05 dan sebelum pemeriksaan formatting-only; tes tidak diulang setelah format.
- **Metadata ME-05:** metadata lokal diperbarui atomik berdasarkan run tersimpan ME-01/02 dan ME-06: `selected_model=LogReg`, versi/status final, penanda kandidat dibekukan sebelum ME-06, serta referensi run/hasil ME-06. Versi yang tercatat saat ME-06 disimpan sebagai `evaluated_model_version`. Loader menerima metadata; label, urutan kelas, dan probabilitas sama pada tiga baris fixture sintetis (`rtol=atol=1e-12`). Tidak ada training/holdout baru.
- **Ruff:** lint dan format terarah pada `ai/ml/models.py`, `ai/ml/predict.py`, `ai/ml/improve.py`, dan `ai/ml/train.py` lulus. Full-repository lint masih melaporkan B904 di `ai/ml/evaluate.py` dan F811 di `tests/test_model.py`; full format check masih menandai lima file. File yang menjadi ownership Najla/Annisa tidak diperbaiki dalam cleanup ini.
- **Smoke/integrasi:** `python run.py --smoke-test` lulus untuk startup, empat rute publik, otorisasi, dan penolakan POST tanpa CSRF. Pemeriksaan kode mengonfirmasi wiring form, route, service, dan template hasil. POST valid memakai model melalui aplikasi dan browser E2E tidak dijalankan; kesiapan produksi tidak diklaim.
- **Invariant:** checksum `model.joblib` `608045250a91dc515f45edb6e4dbb91f7f40e2103ac0cc7abbb5622fb6c4e769`, hasil ME-06 `c2b06d1c69a00c434577717c841927bfa432e1264e207f31333e312c9dedac2e`, run ME-06 `88d92d782df80d252c66c1265f16ce13da58fa4b77073964c55ce9c0e7f45acb`, dan OOF ME-04 `03da49fe4d42c3d5f8e92fb6e96536fac7ba147c1f669aebac4f32731473fc61` tetap identik. Metadata berubah hanya pada pembaruan final ME-05.
- **Dokumentasi dan batas:** panduan Model Engineer diperbarui dari implementasi dan artefak aktual. `docs/API.md`/`docs/ARCHITECTURE.md` masih memuat beberapa TODO lama tentang artefak/ME-05 dan perlu sinkronisasi oleh pemilik kontrak; model card tetap draft QA dan tidak diubah. Environment `.venv` terverifikasi memakai CPython 3.12.10, sedangkan komentar `requirements.txt` menyebut 3.12.13; perbedaan ini perlu dikonfirmasi pemilik dependency.
- **Git:** branch `model-engineer`, HEAD `17cc23c43655c6439c55345b27cec6c6ac606e60`; tidak ada staging, commit, atau push. Perubahan dan artefak lokal sebelumnya tetap ada.
- **File cleanup dokumentasi:** `docs/guides/model-engineer.md` diperbarui dan entri ini ditambahkan. Tidak ada file anggota lain, kode, dataset, model, hasil evaluasi, atau OOF yang diubah dalam Tahap 6–7.
