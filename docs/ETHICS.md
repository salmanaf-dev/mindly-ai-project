# Tata Kelola Etika dan Kajian UU PDP — Mindly (Kelompok 2)

> **Status Dokumen:** Draf Kerja QA & Ethics (`v0.2` — 6 Desember 2026)  
> **Penanggung Jawab:** QA & Ethics Officer (Najla Mutiara Thamrin) — Kelompok 2, S1 Informatika, Fakultas Teknik Universitas Negeri Padang  
> **Batasan Utama:** Sistem ini adalah alat bantu *screening* awal untuk memprioritaskan tawaran layanan konseling, **bukan alat diagnosis medis maupun psikologis**. Model saat ini dilatih dan diuji menggunakan 800 data sintetis (`DATA_SEED = 2`) dan **belum tervalidasi secara klinis**. Data mahasiswa nyata tidak boleh dikumpulkan sebelum tata kelola, penanggung jawab, retensi, dan mekanisme hak subjek data disetujui oleh dosen pengampu serta pihak kampus.

---

## 1A. Batas Percakapan Mindly Assistant

Mindly Assistant dapat melayani percakapan umum tanpa *knowledge base* yang cocok. Ini bukan
klaim bahwa setiap jawaban akurat: model wajib menyatakan ketidakpastian alih-alih mengarang
fakta, sumber, URL, kontak kampus, atau informasi terkini. Bila *knowledge base* publik yang
ditinjau tersedia, jawaban memakai sumber tersebut dan menampilkan sitasi.

Percakapan tidak menerima identitas mahasiswa, jawaban kuesioner, hasil *screening*, atau
catatan konseling. Isi percakapan tidak disimpan. Guard tetap menolak diagnosis, label klinis,
obat, pengganti konselor, dan klaim pemantauan darurat; pesan bahaya segera memberi arahan
menghubungi layanan darurat setempat dan orang tepercaya. Prompt bukan jaminan nol halusinasi;
uji keselamatan dan tinjauan manusia tetap diperlukan sebelum perluasan penggunaan.

---

## 1. Kajian Kepatuhan Privasi (UU No. 27 Tahun 2022 & PP No. 33 Tahun 2026)

Data skor risiko stres berkaitan langsung dengan kondisi kesehatan mental mahasiswa, sehingga dikategorikan sebagai **data pribadi yang bersifat spesifik** menurut **Pasal 4 ayat (2) huruf a UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)** dan wajib diproses dengan pengamanan serta akuntabilitas yang lebih ketat.

Penjelasan UU PDP menegaskan bahwa pemrosesan data spesifik berpotensi menimbulkan dampak risiko yang lebih besar bagi subjek data, termasuk stigma dan diskriminasi. Oleh karena itu, akses terhadap kategori risiko **"tinggi"** dan probabilitas prediksi dibatasi secara ketat.

### Tabel Pemetaan Ketentuan UU PDP pada Sistem Mindly

| Ketentuan Regulasi | Penerapan pada Sistem Kelompok 2 | Kesenjangan & Bukti yang Masih Harus Dilengkapi |
| --- | --- | --- |
| **Pasal 4 ayat (2) huruf a UU PDP**<br>Data dan informasi kesehatan termasuk data pribadi yang bersifat spesifik. | Label kategori **"tinggi"** hanya dapat diakses oleh konselor berwenang. Aplikasi tidak mengumpulkan nama, NIM, email, nomor telepon, alamat, maupun kolom `jenis_kelamin`. | Inventaris aliran data (*data inventory*), kajian risiko identifikasi ulang (*re-identification*), serta penilaian dampak PDP (*DPIA*) sebelum pemrosesan data nyata. |
| **Pasal 20 ayat (1) & (2) huruf a, Pasal 21 ayat (1), Pasal 22 UU PDP; Pasal 30 PP No. 33 Tahun 2026**<br>Kewajiban dasar pemrosesan (persetujuan sah secara eksplisit), penyampaian informasi yang jelas, dan bukti persetujuan terekam. | Persetujuan eksplisit wajib dicentang sebelum *screening* dijalankan, disertai pemberitahuan jelas bahwa hasil bukan diagnosis medis/psikologis. | Penetapan Pengendali Data, tujuan spesifik, penyimpanan versi teks persetujuan, serta pencatatan log persetujuan yang terpisah dari hasil kuesioner (wajib untuk data nyata). |
| **Pasal 16 ayat (2), Pasal 27, & Pasal 28 UU PDP**<br>Pemrosesan terbatas dan spesifik, sah, transparan, serta sesuai dengan tujuan pengumpulan. | Sistem hanya memproses 8 fitur kuesioner gaya hidup/akademik dan hanya digunakan untuk memprioritaskan penawaran sesi konseling sukarela. | Kebijakan pembatasan tujuan tertulis agar data tidak dipakai untuk sanksi akademik maupun evaluasi dosen. |
| **Pasal 8 & Pasal 29 UU PDP**<br>Akurasi, kelengkapan, konsistensi data, serta hak subjek data untuk melengkapi/memperbarui data. | Validasi masukan ketat di sisi *backend*: nilai di luar rentang atau *field* kosong langsung ditolak dengan kode status `HTTP 400`. | Mekanisme bagi subjek data untuk memperbarui atau mengoreksi data apabila pengisian nyata diterapkan. |
| **Pasal 9 & Pasal 11 UU PDP**<br>Hak subjek data untuk menarik kembali persetujuan dan mengajukan keberatan atas pemrosesan otomatis. | Partisipasi bersifat sukarela. Mahasiswa berhak menolak tawaran konseling tanpa konsekuensi akademik, dan prioritas tetap ditinjau langsung oleh konselor (*human-in-the-loop*). | SOP prosedur penarikan persetujuan yang praktis (termasuk mekanisme pencocokan menggunakan kode acak responden). |
| **Pasal 35 sampai Pasal 39 UU PDP**<br>Keamanan, kerahasiaan, pengawasan pihak terlibat, serta pencegahan pemrosesan dan akses tidak sah. | Autentikasi peran konselor, *hashing* kata sandi, proteksi CSRF, *cookie session* `HttpOnly`, jawaban mentah tidak disimpan permanen, dan skor probabilitas dipisahkan ke tabel antrean khusus. | Pengamanan tingkat sistem operasi, enkripsi basis data/cadangan (*backup*), serta pengendalian akses file database (pemisahan tabel saja tidak membatasi pihak dengan akses langsung ke berkas DB). |
| **Pasal 42 sampai Pasal 44 UU PDP**<br>Kewajiban pengendali dalam penghentian pemrosesan, penghapusan, dan pemusnahan data pribadi. | **Belum diterapkan pada lingkungan produksi** (sistem saat ini baru memakai data sintetis uji coba). | Penetapan jadwal retensi data dan pengujian skrip penghapusan/pemusnahan otomatis (*verifikasi detail tiap pasal masih dalam tinjauan*). |
| **Pasal 46 UU PDP**<br>Pemberitahuan tertulis kegagalan pelindungan data paling lambat **3 x 24 jam** kepada subjek data dan lembaga berwenang. | **Belum diterapkan** (masih pada tahap pengembangan prototipe akademik). | Penyusunan SOP tanggap insiden kebocoran data, format notifikasi 3 x 24 jam, dan penetapan penanggung jawab insiden. |

### Status Verifikasi Hukum & Batasan Kepatuhan

* **Verifikasi Regulasi:** Pasal 4, 8, 9, 11, 16, 20–22, 27–29, 35–39, dan 46 telah dicocokkan dengan naskah resmi **UU No. 27 Tahun 2022**; rincian operasional tiap ayat pada Pasal 42–44 serta pemetaan lengkap **PP No. 33 Tahun 2026** (diundangkan 16 Juli 2026, berlaku efektif 16 Januari 2027; termasuk rincian dasar pemrosesan pada Pasal 30) terus diperbarui pada dokumen etika tim.
* **Disclaimer:** Kajian ini disusun sebagai dokumentasi tata kelola etika proyek akademik, **bukan nasihat hukum maupun klaim kepatuhan hukum formal**.
* **Rujukan Resmi:**
  * [Salinan UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (JDIH Kemenkeu)](https://jdih.kemenkeu.go.id/download/46c17b53-4a45-411c-9b76-c6799e5769fc/UU_Nomor_27_Tahun_2022%20Perlindungan%20Data%20Pribadi.pdf)
  * [Informasi PP No. 33 Tahun 2026 (Meridian Hukum)](https://meridianhukum.com/peraturan/pp-no-33-tahun-2026)

---

## 2. Tata Kelola Audit Keadilan (*Fairness*) Offline dan *k-Anonymity* (`QA-01`)

### 2.1 Prinsip Pemisahan Atribut Sensitif dan Evaluasi *Offline*
* **Tidak Digunakan pada Inferensi:** Atribut `jenis_kelamin` (`"L"` dan `"P"`) tidak dikumpulkan melalui antarmuka kuesioner aplikasi maupun dijadikan fitur masukan model prediksi risiko stres.
* **Audit *Offline* Berbasis Label dan Prediksi Final:** Evaluasi kesetaraan dilakukan secara *offline* menggunakan fungsi `audit_high_risk_recall(...)` pada `ai/ml/evaluate.py` dengan memasangkan label aktual, prediksi final model, dan atribut `jenis_kelamin` terpisah dari dataset evaluasi.
* **Metrik Fokus (*High-Risk Recall*):** Audit memfokuskan pengukuran pada *recall* kelas risiko `"tinggi"` untuk masing-masing kelompok (`"L"` dan `"P"`), ukuran anggota kelompok (`n_total`), jumlah kasus positif aktual (`n_high`), selisih absolut disparitas (`disparity_abs`), serta rasio disparitas (`disparity_ratio`).

### 2.2 Penanganan Kelompok Tanpa Kasus Positif (*Zero-Positive Edge Case*)
* Apabila suatu kelompok tidak memiliki kasus positif aktual pada kelas `"tinggi"` (`n_high == 0`), nilai *recall* kelompok tersebut tidak dipaksakan menjadi `0.0` maupun `1.0`, melainkan dilaporkan sebagai **`None` (tidak terdefinisi)** dengan status eksplisit `undefined_no_positive` pada perhitungan disparitas.
* Pendekatan ini mencegah kesimpulan bias semu (*false disparity*) yang muncul akibat pembagian dengan nol atau ketiadaan sampel positif pada subkelompok evaluasi.

### 2.3 Tinjauan *k-Anonymity* dan Batasan Ukuran Sampel
* **Perlindungan Identitas (*k-Anonymity* & Pseudonimisasi):** Setiap catatan evaluasi maupun antrean *screening* tidak memuat pengenal langsung (nama, NIM, email, maupun nomor telepon) dan hanya menggunakan kode acak (UUID) atau indeks sintetis sehingga kombinasi atribut yang tersisa tidak dapat dikaitkan kembali ke individu tertentu.
* **Ambang Interpretasi Kelompok Kecil:** Hasil audit *fairness* per subkelompok hanya ditafsirkan sebagai indikator kecenderungan apabila ukuran kelompok dan jumlah kasus positif memenuhi batas minimum analisis (*k-anonymity* dan kecukupan sampel statistik). Apabila jumlah anggota atau kasus positif suatu kelompok terlalu kecil, hasil audit dicatat beserta keterbatasan sampelnya dan tidak dijadikan klaim kelayakan klinis maupun kepatuhan penuh.
* **Bukti Pengujian Unit:** Logika perhitungan, penanganan kasus nol positif (`None` / `undefined_no_positive`), serta validasi masukan tidak sah terverifikasi melalui *unit test* pada `tests/test_fairness.py`.

---

## 3. Rancangan Lembar Persetujuan Mahasiswa `[DRAFT — OPSIONAL / BELUM UNTUK PRODUKSI]`

> **Status Rancangan:** **DRAFT (Belum Aktif untuk Pengumpulan Data Nyata).** Saat ini sistem Mindly hanya beroperasi menggunakan data sintetis. Bagian bertanda `[ISI]` wajib ditetapkan oleh tim pengembang bersama dosen pengampu dan unit layanan konseling kampus sebelum lembar ini digunakan kepada responden manusia.

### Teks Lembar Persetujuan (`v0.1-draft` — 5 Desember 2026)

**LEMBAR INFORMASI DAN PERSETUJUAN PENGISIAN KUESIONER PRIORITAS TAWARAN KONSELING (MINDLY)**

**1. Identitas Penyelenggara dan Tujuan**  
Kami adalah Kelompok 2 Program Studi S1 Informatika, Fakultas Teknik, Universitas Negeri Padang, dalam rangka proyek akademik mata kuliah *Artificial Intelligence*. Kuesioner ini bertujuan menguji sistem pendukung keputusan yang membantu konselor memprioritaskan penawaran sesi konseling kepada mahasiswa. **Hasil sistem ini bukan merupakan diagnosis medis maupun psikologis, dan model belum tervalidasi secara klinis.**

**2. Data yang Dikumpulkan**  
Sistem hanya meminta delapan indikator kebiasaan dan beban studi: semester, beban SKS, rata-rata jam tidur, jam kerja paruh waktu, jam layar (*screen time*), frekuensi olahraga per minggu, tingkat dukungan sosial, dan IPK. **Kami tidak meminta nama lengkap, NIM, alamat email, maupun nomor telepon.**

**3. Cara Pemrosesan dan Penyimpanan Data**  
Jawaban kuesioner Anda diproses satu kali untuk menghasilkan kategori prioritas risiko dan **tidak disimpan sebagai rekaman jawaban mentah**. Sistem hanya mencatat kode acak (UUID), waktu pengisian, dan kategori hasil. Apabila kategori hasil tergolong **"tinggi"**, nilai probabilitas disimpan pada tabel antrean terpisah untuk ditinjau oleh konselor berwenang. Kami tidak menyimpan daftar penghubung antara kode acak tersebut dengan identitas pribadi Anda.

**4. Pihak yang Dapat Mengakses Hasil**  
Hanya konselor berwenang yang dapat melihat antrean prioritas. Hasil tidak dibagikan kepada dosen pengampu, pimpinan akademik, maupun sesama mahasiswa, serta **tidak digunakan untuk penilaian akademik, sanksi, penolakan bantuan, atau pelabelan publik**.

**5. Hak Anda sebagai Subjek Data**  
Partisipasi Anda bersifat **sepenuhnya sukarela**. Anda berhak menolak mengisi, berhenti kapan saja tanpa konsekuensi akademik, serta berhak menolak tawaran sesi konseling. Anda juga berhak menarik persetujuan melalui `[ISI: kanal dan kontak resmi penarikan persetujuan]` serta mengajukan penghapusan catatan melalui `[ISI: kanal dan kontak resmi penghapusan data]` dengan menyertakan kode acak hasil Anda.

**6. Risiko dan Manfaat**  
Prediksi sistem dapat mengalami kekeliruan (*false positive* maupun *false negative*). Karena informasi risiko stres bersifat sensitif dan berpotensi menimbulkan stigma, mohon tidak menyebarluaskan tampilan hasil kepada pihak lain. Manfaat langsung bagi Anda tidak dijamin, namun Anda dapat memperoleh informasi akses layanan konseling kampus.

**7. Informasi Kontak**  
* Pertanyaan terkait pengelolaan data & privasi: `[ISI: nama penanggung jawab & email/kontak resmi]`
* Layanan Konseling Kampus: `[ISI: kontak resmi Unit Layanan Konseling kampus yang telah diverifikasi]`

**8. Pernyataan Persetujuan Eksplisit**

* ☐ **Persetujuan Pemahaman Batasan (Wajib):** Saya telah membaca informasi di atas dan memahami bahwa hasil sistem ini adalah *screening* awal untuk prioritas tawaran konseling, **bukan diagnosis medis atau psikologis**.
* ☐ **Persetujuan Pemrosesan Data (Wajib):** Saya secara sadar dan sukarela menyetujui pemrosesan delapan jawaban kuesioner saya untuk tujuan *screening*, pencatatan minimal berbasis kode acak, dan antrean tinjauan konselor, serta memahami bahwa saya berhak menolak konseling tanpa konsekuensi akademik.
* ☐ **Persetujuan Atribut Audit Fairness (Opsional — Khusus Kuesioner Validasi Offline):** Saya bersedia mencantumkan informasi jenis kelamin semata-mata untuk audit keadilan (*fairness*) model secara *offline*; data ini tidak dimasukkan ke dalam basis data aplikasi utama.

> **Metadata Pencatatan Persetujuan:** Versi lembar (`v0.1-draft`) dan stempel waktu (*timestamp*) persetujuan dicatat terpisah dari data kuesioner melalui `[ISI: mekanisme pencatatan log persetujuan]`.

### Catatan Internal Tim (Tidak Ditampilkan ke Responden)

1. **Dasar Hukum:** Mengacu pada Pasal 20 ayat (2) huruf a, Pasal 21 ayat (1), dan Pasal 22 UU No. 27 Tahun 2022 (persetujuan eksplisit, penyampaian informasi yang transparan, dan bukti persetujuan terekam).
2. **Mekanisme Hak Penghapusan (Pasal 42–44 UU PDP):** Karena sistem tidak menyimpan nama atau NIM, pemenuhan hak penghapusan data hanya dapat diverifikasi apabila responden menyimpan kode acak (UUID) hasilnya. Tim dan dosen perlu memutuskan apakah UUID ditampilkan di layar hasil responden sebelum uji coba nyata.
3. **Kuesioner Validasi Tambahan:** Jika tim mengumpulkan data validasi tambahan (misalnya minimal 60 responden), pengumpulan wajib menggunakan versi final lembar ini tanpa meminta nama atau NIM.
4. **Batas Kewenangan Prototipe:** Kotak centang (*checkbox*) pada antarmuka demo bukan pengganti persetujuan tata kelola institusi. Mintakan peninjauan dosen pengampu dan unit terkait sebelum digunakan pada mahasiswa nyata.
