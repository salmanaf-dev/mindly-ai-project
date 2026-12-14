# L1 Project Charter - Mindly

## Identitas proyek

| Item | Keterangan |
|---|---|
| Produk | **Mindly - Better Mind, Better Life** |
| Kelompok | Kelompok 2, Artificial Intelligence |
| Program studi | S1 Informatika, Fakultas Teknik, Universitas Negeri Padang |
| Repositori kerja | https://github.com/salmanaf-dev/mindly-ai-project |
| Topik jalur A | Klasifikasi tingkat risiko stres mahasiswa (multiclass classification) |

## Latar belakang dan masalah

Konselor kampus memiliki waktu terbatas untuk meninjau kuesioner kesejahteraan mahasiswa.
Mindly direncanakan sebagai prototipe screening pendidikan untuk membantu mengurutkan
tawaran dukungan sukarela. Sistem tidak mendiagnosis kondisi medis atau psikologis,
tidak menentukan sanksi akademik, dan keputusan tindak lanjut tetap berada pada konselor.

Rumusan masalah:

1. Bagaimana perbandingan Macro F1 dan recall kelas risiko tinggi antara model kandidat
   dan DummyClassifier?
2. Faktor kuesioner apa yang berkaitan dengan hasil model dan kesalahan prediksi kelas
   risiko tinggi?
3. Apakah recall kelas risiko tinggi berbeda antarkelompok L/P pada audit offline,
   dengan ukuran sampel setiap kelompok dilaporkan?

## Tujuan dan keberhasilan

1. Mengembangkan model klasifikasi tiga kelas: rendah, sedang, dan tinggi.
2. Membandingkan DummyClassifier, Logistic Regression, Random Forest, dan MLP memakai
   stratified 5-fold CV pada data latih.
3. Menyediakan aplikasi Flask lokal untuk screening, persetujuan eksplisit, dan antrean
   tinjauan konselor yang terlindungi.
4. Mendokumentasikan evaluasi, analisis kesalahan, audit fairness offline, dan batas etika.

Target evaluasi adalah Macro F1 minimal 0.65 (aspirasi 0.75), recall kelas tinggi
minimal 0.80 (aspirasi 0.85), dan kesalahan tinggi menjadi rendah sebanyak 0.
Target ini bukan jaminan hasil dan tidak boleh dicapai dengan memilih model atau threshold
menggunakan data uji akhir.

## Ruang lingkup

**Termasuk:**

- Dataset sintetis 800 baris berdasarkan formula dosen, delapan fitur tetap: semester,
  beban SKS, jam tidur, jam kerja, jam layar, olahraga per minggu, dukungan sosial, dan IPK.
- Split stratified 80/20 dengan seed 42; pemilihan model/threshold hanya melalui CV data
  latih; evaluasi holdout akhir sekali setelah seleksi dibekukan.
- Antarmuka screening tiga langkah, autentikasi konselor, antrean prioritas, validasi,
  CSRF, dan log audit minimal tanpa identitas langsung.
- Penjelasan hasil sebagai dukungan informasi untuk tinjauan manusia, bukan diagnosis.

**Di luar ruang lingkup:**

- Diagnosis klinis, terapi, resep/obat, pemantauan darurat, atau pengganti konselor.
- Keputusan akademik, sanksi, atau kewajiban mengikuti konseling berdasarkan skor.
- Pengumpulan data mahasiswa nyata sebelum tata kelola, penanggung jawab, retensi,
  persetujuan, dan mekanisme hak subjek data disetujui.
- Penyimpanan nama, NIM, email, jawaban mentah, gender, atau isi percakapan pada log
  aplikasi.

Asisten LLM/RAG adalah komponen tambahan, bukan luaran utama klasifikasi. Bila diaktifkan,
ia hanya menggunakan pertanyaan umum dan basis pengetahuan publik yang ditinjau; ia tidak
menerima data screening, hasil model, identitas, atau catatan konseling.

## Data, metode, dan batasan

Data utama bersifat sintetis. Gender tidak menjadi fitur model dan hanya dapat digunakan
untuk audit fairness offline dengan pelaporan ukuran sampel serta k-anonymity. Seluruh
metrik, confusion matrix 3x3, per-class precision/recall/F1, ROC-AUC bila tersedia, dan
analisis kesalahan harus dihasilkan dari skrip yang dapat direproduksi.

Keterbatasan utama: data sintetis tidak membuktikan validitas klinis, fairness pada populasi
nyata, atau kesiapan penggunaan operasional. Keluaran sistem hanya boleh membantu konselor
memprioritaskan tawaran dukungan; mahasiswa dapat menolak tanpa konsekuensi akademik.

## Peran anggota

| Anggota | Peran dan tanggung jawab |
|---|---|
| Muhammad Salman Alfarisi | Project Manager & Tech Lead; kontrak, integrasi, review, dan rilis |
| Annisa Apriliyanty Balqis | Data Engineer; dataset, validasi, EDA, dan kurasi KB publik |
| Firdaus Saputra | Model Engineer; model, evaluasi, analisis kesalahan, dan artefak |
| Fajar Rizky Kurniawan | App & Integration Engineer; Flask, DB, autentikasi, dan UI |
| Najla Mutiara Thamrin | QA & Ethics Officer; pengujian, fairness, privasi, dan dokumentasi etika |

Kontribusi harus dibuktikan melalui commit, logbook, dan artefak nyata. Bantuan AI harus
dinyatakan bersama lingkup serta cara verifikasinya; bantuan AI bukan bukti kontribusi anggota.

## Risiko dan mitigasi awal

| Risiko | Dampak | Mitigasi | Pemilik/trigger |
|---|---|---|---|
| Data sintetis dianggap bukti klinis | Tinggi | Disclaimer, model card, tanpa klaim validasi klinis | Najla / semua komunikasi |
| Recall tinggi tidak mencapai target | Tinggi | CV pada data latih, perbaikan terdokumentasi, laporan trade-off jujur | Firdaus / hasil CV |
| Leakage atau overfitting | Tinggi | Holdout disegel, scaler dalam pipeline, seleksi hanya melalui CV | Firdaus / perubahan eksperimen |
| Kebocoran data atau probabilitas | Tinggi | Minimasi data, otorisasi, no-store, audit minimal, consent | Fajar + Najla / perubahan DB atau data nyata |
| Integrasi antaranggota terlambat | Sedang | Kontrak bersama, PR kecil, CI, dan review dependensi | Salman / task terblokir |
| Asisten memberi informasi tidak aman | Sedang | Sumber KB ditinjau, guardrail, tanpa data sensitif, review safety | Firdaus + Najla / aktivasi asisten |

Risiko hanya dapat ditutup dengan bukti dan tanggal pembaruan; tidak ada persetujuan dosen,
reviewer, atau kepatuhan hukum yang diasumsikan.

## Luaran dan rencana akademik

| Luaran | Isi rencana |
|---|---|
| L1 | Project Charter ini: masalah, tujuan, ruang lingkup, risiko, peran, dan batas etika |
| L2/L3 | Desain, repositori, Kanban, logbook, serta pembagian kontribusi |
| L4 | Progres data/model awal dan bukti eksperimen CV |
| L5 | Perbaikan model, demo aplikasi, dan review etika |
| L6 | Laporan teknis, repo runnable, model card, bukti uji, slide, dan video |
| L7 | Refleksi individu dan peer assessment melalui LMS |

Jadwal, artefak, kontrak API, arsitektur, kebijakan etika, backlog, serta bukti implementasi
dikelola terpisah di [ARCHITECTURE.md](ARCHITECTURE.md), [API.md](API.md),
[ETHICS.md](ETHICS.md), [TASKS.md](TASKS.md), dan [LOGBOOK.md](LOGBOOK.md). Dokumen ini
tetap charter L1; ia tidak memuat skor eksperimen, status implementasi, atau hasil akhir.

## Persetujuan dan tindak lanjut

- Validasi kebutuhan konselor: belum dicatat; metode dan bukti perlu ditambahkan setelah
  dilakukan.
- Persetujuan CP1/LMS: tidak diasumsikan; tautan dan bukti perlu dicatat oleh tim.
- Penggunaan data mahasiswa nyata: dilarang sampai tata kelola dan persetujuan institusional
  terdokumentasi.
- Perubahan ruang lingkup utama harus dicatat pada arsitektur/backlog dan ditinjau pemilik
  yang terdampak.

