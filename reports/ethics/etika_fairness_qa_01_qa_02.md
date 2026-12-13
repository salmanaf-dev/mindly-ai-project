# Laporan Audit Etika, Fairness, dan Pelindungan Data — Mindly

> **Status Dokumen:** Final Rilis L6 (`v1.0` — 12 Desember 2026)  
> **Penanggung Jawab:** QA & Ethics Officer — Najla Mutiara Thamrin (`25343024`), Kelompok 2, S1 Informatika, Fakultas Teknik Universitas Negeri Padang  
> **Dokumen Acuan Tata Kelola:** `docs/ETHICS.md` & `reports/model/model_card.md`  
> **Catatan Batasan:** Sistem ini adalah alat bantu *screening* awal untuk memprioritaskan penawaran layanan konseling, **bukan alat diagnosis medis maupun psikologis**. Evaluasi pada dokumen ini menggunakan 800 data sintetis (`DATA_SEED = 2`) dan **belum tervalidasi secara klinis**.

---

## 1. Ringkasan Audit *Fairness* Offline per Jenis Kelamin (`QA-01`)

### Metodologi & Prinsip Pengujian
* **Pemisahan Fitur Sensitif:** Atribut `jenis_kelamin` (`L` = laki-laki, `P` = perempuan) **tidak pernah digunakan** sebagai fitur pelatihan model maupun masukan formulir aplikasi web agar prediksi murni didasarkan pada 8 indikator gaya hidup dan beban studi.
* **Fungsi Evaluasi:** Perhitungan dilakukan secara *offline* melalui fungsi `audit_high_risk_recall` pada modul `ai/ml/evaluate.py` terhadap 160 sampel data uji (*holdout* sintetis `ME-06` setelah kandidat model dibekukan).
* **Penanganan Kasus Tepi (*Edge Case*):** Apabila sebuah subkelompok tidak memiliki sampel aktual kelas `"tinggi"` ($TP + FN = 0$), fungsi mengembalikan status `undefined_no_positive` untuk mencegah pembagian nol yang menyesatkan.

### Hasil Evaluasi *Holdout* (`ME-06`, $n = 160$)

| Kelompok / Metrik | Ukuran Sampel ($n$) | Positif Aktual (`"tinggi"`) | *Recall* Kelas `"tinggi"` | Status & Catatan |
| --- | :---: | :---: | :---: | --- |
| **Laki-laki (`L`)** | 90 | 19 | **0,7895** (`0,789474`) | `defined` — Dihitung *offline* via `audit_high_risk_recall` |
| **Perempuan (`P`)** | 70 | 12 | **0,7500** (`0,750000`) | `defined` — Dihitung *offline* via `audit_high_risk_recall` |
| **Selisih *Recall* Absolut (`disparity_abs`)** | — | — | **0,0395** (`0,039474`) | Selisih absolut $|0,789474 - 0,750000|$ pada *holdout* sintetis |
| **Rasio *Recall* (`disparity_ratio`)** | — | — | **0,95** | Rasio $\min / \max$ ($0,750000 / 0,789474$) |

### Interpretasi & Keterbatasan Audit `QA-01`
* Pada evaluasi *holdout* sintetis ($n = 160$), selisih *recall* kelas `"tinggi"` antara kelompok `L` dan `P` tercatat sebesar `0,0395` dengan rasio kesetaraan `0,95`.
* Hasil ini berlaku khusus pada data *holdout* sintetis dan **tidak menjamin ketiadaan bias pada populasi mahasiswa nyata**. Audit ulang dengan ukuran sampel yang memadai wajib dilakukan sebelum penerapan pada data lapangan.

---

## 2. Status Audit *k-Anonymity* & Re-identifikasi (`QA-02`)

* **Fokus Pemeriksaan:** Potensi identifikasi ulang melalui kombinasi atribut kuasi-pengenal (*quasi-identifiers*) seperti `semester`, `beban_sks`, dan `ipk`.
* **Kontrol Prototipe Saat Ini:**
  * Formulir dan basis data operasional (`screening_audit` dan `counselor_priority`) tidak menyimpan nama lengkap, NIM, email, nomor telepon, maupun atribut `jenis_kelamin`.
  * Setiap entri diidentifikasi hanya melalui kode acak (`UUID`) tanpa menautkan jawaban mentah kuesioner ke identitas pengguna.
* **Status (`QA-02`):** **Dalam audit (`QA-02`)** — Sebelum publikasi data turunan atau pengumpulan data nyata, wajib ditetapkan ambang minimum $k$-anonymity beserta prosedur *binning*/supresi apabila ditemukan kelompok dengan ukuran di bawah ambang aman.

---

## 3. Matriks Risiko Etika, Mitigasi, dan Kepatuhan UU PDP

Mengacu pada **UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)** (khususnya Pasal 4 ayat (2) huruf a mengenai data pribadi spesifik berupa data kesehatan), berikut status pengendalian risiko pada prototipe Mindly:

| Risiko Etika | Dampak Potensial | Mitigasi Teknis & Prosedural | Status Implementasi |
| --- | --- | --- | --- |
| **Stigma & Pelabelan** | Diskriminasi sosial bila label `"tinggi"` diketahui pihak luar. | Halaman `/prioritas` dibatasi hanya untuk peran konselor dan hanya menampilkan ID acak (`UUID`). | Diterapkan pada prototipe |
| **Salah Tafsir Diagnosis** | Pengguna menganggap skor aplikasi sebagai diagnosis medis resmi. | Setiap hasil menampilkan peringatan *"Bukan Diagnosis"* serta kontak layanan konseling kampus. | Diterapkan pada prototipe |
| **Kebocoran Data Sensitif** | Eksposur status kesehatan mental mahasiswa. | Tanpa nama/NIM; log hanya mencatat `UUID`, waktu, dan kategori; penguatan OS & *backup* dijadwalkan sebelum produksi. | Sebagian diterapkan |
| **Identifikasi Ulang (*Re-identification*)** | Pelacakan identitas lewat kombinasi `semester`, `beban_sks`, dan `ipk`. | Audit *k-anonymity* (`QA-02`) serta rencana *binning*/supresi apabila data turunan nyata dipublikasikan. | Dalam audit (`QA-02`) |
| **Bias Antar Jenis Kelamin** | Ketimpangan deteksi risiko tinggi pada kelompok `L` atau `P`. | Audit *recall* per kelompok (`audit_high_risk_recall`) dengan ukuran sampel eksplisit dan pelaporan transparan atas kesenjangan yang ditemukan. | Diaudit pada *holdout* sintetis (`QA-01`) |
| **Penyalahgunaan untuk Keputusan** | Skor dianggap diagnosis atau dipakai untuk keputusan akademik. | Dilarang memakai model untuk diagnosis, penilaian/sanksi akademik, penolakan bantuan, atau keputusan otomatis. Setiap prioritas wajib ditinjau konselor; tawaran konseling sukarela. | Batas penggunaan prototipe |
| **Paksaan Layanan** | Mahasiswa merasa diwajibkan mengikuti konseling. | Penawaran bersifat sukarela dan penolakan tidak berdampak pada nilai maupun status akademik. | Diterapkan pada alur |
| **Kegagalan Pelindungan Data** | Keterlambatan penanganan bila terjadi pelanggaran keamanan data. | Penyusunan SOP notifikasi tertulis maks. **$3 \times 24$ jam** sesuai Pasal 46 UU PDP sebelum *deployment* nyata. | Belum diterapkan (Pra-produksi) |
| **Penyimpanan Tanpa Batas** | Penumpukan data sensitif melebihi masa kebutuhan layanan. | Penetapan jadwal retensi dan prosedur penghapusan teruji sesuai Pasal 42–44 UU PDP sebelum *deployment* nyata. | Belum diterapkan (Pra-produksi) |

---

## 4. Tata Kelola Etika Fitur Pendukung Chatbot LLM

* **Peran Terbatas:** Chatbot berbasis *Knowledge Base* LLM berfungsi semata-mata sebagai asisten informasi umum alur konseling dan edukasi pengelolaan stres ringan, bukan tenaga profesional maupun alat diagnosis.
* **Pembatasan Konteks (*Guardrails*):** Instruksi sistem menolak permintaan diagnosis klinis dan saran obat, serta mengarahkan mahasiswa ke konselor kampus atau tenaga kesehatan berwenang.
* **Minimisasi Data & Kredensial:** Percakapan pengguna tidak menyertakan nama maupun NIM, dan kredensial API disimpan secara terpisah di file `.env` yang dikecualikan dari repositori melalui `.gitignore`.