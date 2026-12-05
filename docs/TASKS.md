# Backlog per peran

Usulan kartu maksimal satu hari per task; awalnya semua **To Do**, kecuali fondasi bootstrap
yang dicatat terpisah pada implementation-report.md. Tanggal merupakan rencana,
bukan klaim pekerjaan lampau. Papan: To Do / In Progress / Review / Done.
Semua anggota menulis kode, commit asli, dokumentasi, logbook, serta materi/bagian presentasi.

Review 6 Desember 2026: kode DE-01/02/03 dari commit ec9c080 dan d86b353 tersedia.
Perbaikan validator dan pelestarian README beserta tes regresi dilakukan dengan bantuan
Codex atas instruksi Salman; bukan atribusi tambahan kepada anggota lain.
Luaran kode/data ditinjau; logbook dan laporan akademik anggota tetap perlu dilengkapi.

| ID | Pemilik | Tenggat WIB | Tugas / acceptance criteria | Dependensi |
|---|---|---|---|---|
| PM-01 | Muhammad Salman Alfarisi | 6 Des | Review kontrak/charter; konfirmasi ADR-01/02/03 ke dosen dan simpan jawaban | Fondasi |
| PM-02 | Salman | 7 Des | Susun papan, daftar CP2/L4, tautan bukti; konfigurasi remote hanya setelah izin | DE-01, ME-02 |
| PM-03 | Salman | 10 Des | Review PR kontrak dan demo CP3; tulis keputusan, tanpa approval fiktif | AE-01/02 |
| PM-04 | Salman | 12 Des | Verifikasi paket L6, README bersih, tagv1.0 setelah QA dan otorisasi | QA-03 |
| DE-01 | Annisa Apriliyanty Balqis | 6 Des | generate.py: formula/urutan RNG seed2 persis PDF, 800 baris, UUID independen | Kontrak fitur |
| DE-02 | Annisa | 6 Des | data/generate.py validate_dataset: kolom/rentang/label/ID unik tervalidasi; invalid data ditolak | DE-01 |
| DE-03 | Annisa | 7 Des | data/analyze.py: grafik dan proporsi aktual reproducible; data README/checksum | DE-02 |
| ME-01 | Firdaus Saputra | 6 Des | train.py: alur fit hanya latih, split test tercatat dan disegel | DE-02 |
| ME-02 | Firdaus | 7 Des | ai/ml/train.py compare_models: empat kandidat CV5, hasil_cv.csv, CM OOF, fitting diagnosis | ME-01 |
| ME-03 | Firdaus | 8 Des | improve.py: class weights dan grid f1_macro; hasil_perbaikan.csv | ME-02 |
| ME-04 | Firdaus | 8 Des | ai/ml/improve.py select_high_risk_threshold: OOF latih, tradeoff dan aturan identik inferensi | ME-03 |
| ME-05 | Firdaus | 9 Des | ai/ml/models.py export_model: model+metadata atomik dan parity reload; model card | ME-04 |
| ME-06 | Firdaus | 10 Des | evaluate.py: final test sekali, P/R/F1, AUC, CM eksplisit, high-as-low | Seleksi beku |
| ME-07 | Firdaus | 10 Des | ai/ml/evaluate.py analyze_errors: faktor dan profil missed-high tanpa identitas | ME-06 |
| AE-01 | Fajar Rizky Kurniawan | 8 Des | Uji UI3 langkah di browser/mobile, revisi aksesibilitas dan validasi feedback | Fondasi form |
| AE-02 | Fajar | 9 Des | Integrasi artefak nyata, kontak terverifikasi, error503, demo konselor | ME-05 |
| AE-03 | Fajar | 10 Des | Auth hardening: throttle login, provisioning, kebijakan sesi, uji multioperator | QA review |
| AE-04 | Fajar | 11 Des | Alur kontak sukarela hanya jika disetujui; retensi/penghapusan dan uji transaksi | ADR-02/07, QA-02 |
| QA-01 | Najla Mutiara Thamrin | 10 Des | ai/ml/evaluate.py audit_high_risk_recall: recall L/P, n grup/n tinggi, disparity dan k-anonymity | ME-06 |
| QA-02 | Najla | 10 Des | Review UU PDP resmi, consent/retensi/akses; draft model card | ADR-02/07 |
| QA-03 | Najla | 11 Des | Enam skenario terhadap model final, browser E2E, laporan bukti; regresi privasi | AE-02, ME-06 |
| ALL-01 | Kelima anggota | 12 Des | Isi laporan, >=8 APA terverifikasi, slide8–12, video1–2 menit, kontribusi asli | Luaran teknis |
| ALL-02 | Kelima anggota | 14 Des | Presentasi10+QA5 menit, refleksi individu dan peer assessment | Paket L6 |
| QA-04 | Najla + Fajar | Sebelum laporan Module6 | >=3 screenshot input sintetis berbeda dan isi log tanpa identitas di reports/testing/screenshots | Model final |

Ekstensi opsional berikut bukan syarat penyelesaian klasifikasi dan tidak boleh menunda L6.
Status semuanya To Do; fondasi modul sudah tersedia, bukan chatbot siap rilis.

| ID | Pemilik | Acceptance criteria | Dependensi |
|---|---|---|---|
| KB-01 | Annisa | Sumber publik nyata pada empat kategori KB, sumber/reviewer/status/privasi jelas | Review Najla |
| AI-01 | Firdaus | Konfigurasi provider milik tim, uji kompatibilitas/error tanpa data mahasiswa | LLM tetap opt-in |
| AI-02 | Firdaus + Annisa | Evaluasi retrieval dengan pertanyaan berlabel, jelaskan lexical baseline/false matches | KB-01 |
| QA-AI-01 | Najla | Uji safety multilingual/injection/clinical/privacy, periksa factual support | KB-01, AI-01 |
| AE-AI-01 | Fajar | Jika chatbot diminta kemudian: consent eksplisit, rate limit, rendering teks aman, tanpa screening context | QA-AI-01 |

Catatan dependensi lintas pemilik: DE memakai feature_schema; ME memakai split/validator DE;
AE memakai model/metadata ME; QA memakai keluaran prediksi dan grup offline.
Perubahan kontrak wajib proposal dampak dan review Salman. Jangan menyelesaikan
seluruh tugas anggota atas nama Tech Lead atau mengatribusi bootstrap sebagai commit anggota.

