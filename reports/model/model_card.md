# Model Card — Mindly Student Stress Risk Classifier `[DRAFT]`

> **Status Dokumen:** **DRAFT (`v0.1-draft` — 6 Desember 2026)**  
> **Penanggung Jawab:** QA & Ethics Officer (Najla Mutiara Thamrin) — Kelompok 2, S1 Informatika, Fakultas Teknik Universitas Negeri Padang  
> **Rujukan Tata Kelola & UU PDP:** [`docs/ETHICS.md`](../../docs/ETHICS.md)  
> **Catatan Pengisian:** Bagian bertanda `[ISI SETELAH EVALUASI FINAL]` wajib diisi secara objektif oleh QA & Ethics Officer bersama Model Engineer setelah model final dan audit *offline* selesai dijalankan. Jangan menuliskan klaim lulus atau aman sebelum bukti uji tersedia.

---

## 1. Ringkasan Model & Tujuan Penggunaan

| Komponen | Keterangan |
| --- | --- |
| **Nama & Versi Model** | Mindly Student Stress Risk Classifier (`v0.1-draft`) |
| **Tujuan Penggunaan** | Membantu konselor memprioritaskan mahasiswa yang lebih awal ditawarkan layanan konseling berdasarkan indikator gaya hidup dan beban studi. |
| **Pengguna Utama** | Konselor Unit Layanan Konseling / Klinik Kampus (*human-in-the-loop*; seluruh antrean prioritas wajib ditinjau manusia). |
| **Penggunaan di Luar Tujuan** | Diagnosis klinis/medis/psikologis, dasar sanksi atau penilaian akademik, penolakan bantuan, pelabelan publik, serta pengambilan keputusan otomatis tanpa tinjauan konselor. |
| **Status Validasi** | **Prototipe sintetis — belum tervalidasi secara klinis.** Hanya digunakan untuk demonstrasi akademik; data nyata tidak dikumpulkan sebelum tata kelola disetujui. |
| **Dataset & Pembagian** | 800 baris data sintetis (`DATA_SEED = 2`; distribusi kelas: rendah 41,9%, sedang 38,9%, tinggi 19,2%).<br>**8 Fitur Input:** `semester`, `beban_sks`, `jam_tidur`, `jam_kerja`, `jam_layar`, `olahraga_per_minggu`, `dukungan_sosial`, `ipk`.<br>**Atribut Audit Offline:** `jenis_kelamin` (`L`/`P`) — *tidak digunakan sebagai fitur latih maupun input aplikasi*. |
| **Arsitektur & Parameter** | `[ISI SETELAH EVALUASI FINAL: nama algoritma terbaik, hyperparameter, strategi class_weight, dan ambang batas (threshold) kelas "tinggi"]` |
| **Metode Validasi** | Pembagian *stratified* 80/20 (`random_state = 42`), validasi silang *5-fold stratified CV* pada data latih dengan `StandardScaler` di dalam `Pipeline`, dan evaluasi satu kali pada data uji (*hold-out test set*). |
| **Metrik Target** | *Recall* kelas **"tinggi"** (target minimal `0,75`; target baik `0,80`) dan *Macro F1-Score* (target minimal `0,65`). |
| **Hasil Evaluasi Data Uji** | *Macro F1:* `[ISI]` \| *Recall* kelas "tinggi": `[ISI]` \| Kasus "tinggi" salah diprediksi "rendah": `[ISI]` kasus \| Perbandingan terhadap *baseline*: `[ISI]` |
| **Audit Fairness Gender (`QA-01`)** | *Recall* "tinggi" Laki-laki (`L`): `[ISI]` (`n = [ISI]`, positif `= [ISI]`)<br>*Recall* "tinggi" Perempuan (`P`): `[ISI]` (`n = [ISI]`, positif `= [ISI]`)<br>Selisih *recall* & catatan ketidakpastian: `[ISI]` *(Catatan: grup tanpa kasus positif wajib dilaporkan sebagai **tidak terdefinisi**)* |
| **Kontrol Privasi Terpasang** | Persetujuan eksplisit per sesi; bebas nama, NIM, email, dan gender pada aplikasi; jawaban mentah tidak disimpan permanen; identifikasi berbasis UUID acak; probabilitas disimpan pada tabel antrean terpisah khusus peran konselor. |
| **Dasar Hukum** | UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi & PP No. 33 Tahun 2026 (rincian pada [`docs/ETHICS.md`](../../docs/ETHICS.md); bukan klaim kepatuhan hukum). |

---

## 2. Keterbatasan Teknis & Metodologis

1. **Ketergantungan pada Data Sintetis:** Dataset dibangkitkan dari formula skor deterministik dengan *noise* terkendali, sehingga belum mencerminkan kompleksitas psikologis mahasiswa sesungguhnya dan belum tervalidasi secara klinis.
2. **Ukuran Sampel Uji Terbatas:** Data uji berjumlah 160 baris dengan sekitar 31 kasus berisiko "tinggi". Perbedaan metrik antar subkelompok (`L`/`P`) pada ukuran sampel kecil dapat dipengaruhi varians statistik acak, sehingga tidak boleh ditafsirkan sebagai jaminan kesetaraan performa penuh.
3. **Cakupan Fitur Terbatas:** Delapan indikator kuesioner tidak mencakup riwayat medis, trauma, kondisi keluarga, maupun faktor psikososial mendalam lainnya.
4. **Asimetri Risiko Kesalahan (*False Negative*):** Kesalahan paling berisiko adalah mahasiswa kategori **"tinggi"** yang diprediksi **"rendah"** karena berpotensi menunda penawaran bantuan; jumlah kasus ini wajib dilaporkan secara terpisah pada hasil akhir.
5. **Batas Anonimitas Pseudonim:** Penggunaan UUID dan pemisahan tabel antrean belum menjamin anonimitas mutlak apabila terjadi akses langsung ke berkas basis data atau kombinasi atribut kuasi-pengenal (`semester`, `beban_sks`, `ipk`); perhitungan *k-anonymity* dicatat pada laporan audit (`QA-02`).

---

## 3. Matriks Risiko Etika dan Mitigasi

| Risiko Etika | Dampak Potensial | Mitigasi Teknis & Prosedural | Status |
| --- | --- | --- | --- |
| **Stigma & Pelabelan** | Diskriminasi sosial bila label "tinggi" diketahui pihak luar. | Halaman `/prioritas` dibatasi hanya untuk peran konselor dan hanya menampilkan ID acak (UUID). | Diterapkan pada prototipe |
| **Salah Tafsir Diagnosis** | Pengguna menganggap skor aplikasi sebagai diagnosis medis resmi. | Setiap hasil menampilkan peringatan *"Bukan Diagnosis"* serta kontak layanan konseling kampus. | Diterapkan pada prototipe |
| **Kebocoran Data Sensitif** | Eksposur status kesehatan mental mahasiswa. | Tanpa nama/NIM; log hanya mencatat UUID, waktu, dan kategori; penguatan OS & *backup* dijadwalkan sebelum produksi. | Sebagian diterapkan |
| **Identifikasi Ulang (*Re-identification*)** | Pelacakan identitas lewat kombinasi `semester`, `beban_sks`, dan `ipk`. | Audit *k-anonymity* (`QA-02`) serta rencana *binning*/supresi apabila data turunan nyata dipublikasikan. | Dalam audit (`QA-02`) |
| **Bias Antar Jenis Kelamin** | Ketimpangan deteksi risiko tinggi pada kelompok `L` atau `P`. | Audit *recall* per kelompok dengan ukuran sampel eksplisit dan pelaporan transparan atas kesenjangan yang ditemukan. | Dalam audit (`QA-01`) |
| **Paksaan Layanan** | Mahasiswa merasa diwajibkan mengikuti konseling. | Penawaran bersifat sukarela dan penolakan tidak berdampak pada nilai maupun status akademik. | Diterapkan pada alur |
| **Kegagalan Pelindungan Data** | Keterlambatan penanganan bila terjadi pelanggaran keamanan data. | Penyusunan SOP notifikasi tertulis maks. **3 x 24 jam** sesuai Pasal 46 UU PDP sebelum deployment nyata. | Belum diterapkan (Pra-produksi) |
| **Penyimpanan Tanpa Batas** | Penumpukan data sensitif melebihi masa kebutuhan layanan. | Penetapan jadwal retensi dan prosedur penghapusan teruji sesuai Pasal 42–44 UU PDP sebelum deployment nyata. | Belum diterapkan (Pra-produksi) |

---

## 4. Kontak dan Versi

* **Kontak Layanan Konseling Resmi:** `[ISI: dikonfigurasi dan diverifikasi pihak kampus; tim tidak mengarang kontak]`
* **Penanggung Jawab Model Card:** QA & Ethics Officer Kelompok 2 (Najla Mutiara Thamrin)
* **Versi Dokumen:** `v0.1-draft` (6 Desember 2026)
