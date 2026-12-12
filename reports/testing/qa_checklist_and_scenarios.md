# Kerangka Pengujian Aplikasi & Bukti Serahan (`QA-03` & `QA-04`) — Mindly

> **Status Dokumen:** DRAFT (Menunggu penyelesaian `ME-06` dan `AE-02` sebelum eksekusi terhadap model final)\
> **Penanggung Jawab:** Najla Mutiara Thamrin (`QA-03`), Najla + Fajar Rizky Kurniawan (`QA-04`)\
> **Lokasi Bukti Tangkapan Layar:** `reports/testing/screenshots/`\
> **Aturan Privasi Pengujian:** Seluruh pengujian aplikasi dan tangkapan layar **wajib menggunakan 100% data sintetis** dan **bebas dari identitas pribadi** (tanpa nama, NIM, email, nomor telepon, maupun kredensial pribadi).

---

## 1. Daftar 6 Skenario Uji Aplikasi & Regresi Privasi (`QA-03`)

| No | Nama Skenario | Tujuan & Kriteria Penerimaan | Langkah Singkat Pengujian | Hasil Aktual (`PASS`/`FAIL`) & Catatan Bukti |
| --- | --- | --- | --- | --- |
| **1** | **Alur *Screening* Normal & Klasifikasi Risiko** | Menguji pengisian 8 fitur valid dan persetujuan eksplisit menghasilkan kategori (`rendah`/`sedang`/`tinggi`) dan probabilitas dari model final. | 1\. Buka form *screening* dengan model final aktif.<br>2. Centang persetujuan wajib.<br>3. Kirim kombinasi fitur sintetis yang valid.<br>4. Periksa respons dan kategori hasil. | `[ISI SETELAH EKSEKUSI: status HTTP, kategori, ringkasan bukti]` |
| **2** | **Validasi Input & Proteksi CSRF** | Memastikan input kosong/di luar rentang fitur serta permintaan tanpa token CSRF pada *endpoint* terkait ditolak (`HTTP 400`). | 1\. Kirim *payload* dengan nilai di luar rentang (mis. `jam_tidur` tidak valid) atau *field* kosong.<br>2. Kirim `POST` ke `/screening`, `/login`, dan `/logout` tanpa `X-CSRFToken`.<br>3. Verifikasi penolakan dan integritas *state*. | `[ISI SETELAH EKSEKUSI: kode status & perilaku aplikasi]` |
| **3** | **Antrean Prioritas Konselor (`/prioritas`) & Otorisasi** | Memastikan `/prioritas` menolak akses tanpa *login* (`401`/redirect), dan setelah *login* konselor menampilkan kasus `"tinggi"` secara terurut. | 1\. Akses `/prioritas` tanpa sesi konselor.<br>2. *Login* menggunakan akun uji konselor.<br>3. Kirim input sintetis kategori `"tinggi"` lalu periksa urutan antrean di `/prioritas`. | `[ISI SETELAH EKSEKUSI: status akses & urutan antrean]` |
| **4** | **Regresi Privasi & Minimalisasi Data** | Memastikan setiap submisi menghasilkan `respondent_id` anonim unik, tidak menyimpan identitas pribadi di `screening_audit` maupun `counselor_priority`, dan tidak membocorkan konteks ke LLM eksternal. | 1\. Lakukan beberapa submisi sintetis.<br>2. Periksa skema & isi tabel `screening_audit` dan `counselor_priority`.<br>3. Verifikasi tidak ada nama/NIM/email/jawaban mentah tersimpan. | `[ISI SETELAH EKSEKUSI: bukti cuplikan log/DB bebas identitas]` |
| **5** | **Penanganan *Error* Artefak / Layanan (`503` / *Fallback*)** | Memastikan aplikasi menangani kondisi artefak model hilang/tidak tepercaya atau gangguan layanan secara aman dan informatif tanpa *crash* mentah. | 1\. Simulasikan kondisi artefak model tidak tersedia/tidak valid sesuai integrasi `AE-02`.<br>2. Akses rute *screening* dan kirim permintaan.<br>3. Periksa kode status (`503`) dan pesan yang ditampilkan. | `[ISI SETELAH EKSEKUSI: kode status & tampilan pesan error]` |
| **6** | **Pengujian *End-to-End* (E2E) di *Browser*** | Memastikan alur antarmuka di *browser* berjalan lancar dari pengisian kuesioner hingga tampilan hasil/antrean tanpa *error* tampilan atau konsol. | 1\. Jalankan aplikasi lokal (`python run.py`) dan buka di *browser*.<br>2. Uji alur pengisian form, peringatan validasi UI, hasil *screening*, dan navigasi konselor.<br>3. Periksa *Developer Console* untuk memastikan bebas galat. | `[ISI SETELAH EKSEKUSI: catatan pengujian browser & status]` |

---

## 2. Rencana Bukti Tangkapan Layar & Log Tanpa Identitas (`QA-04`)

### Aturan Penamaan & Kebersihan Data

* Simpan seluruh tangkapan layar di folder `reports/testing/screenshots/`.
* Gunakan nilai input **100% sintetis** (bukan data mahasiswa nyata).
* Pastikan bilah alamat *browser*, nama tab, isi form, dan cuplikan log **tidak memuat informasi identitas pribadi** apa pun.

### Daftar Tangkapan Layar yang Direncanakan (`>= 3` Input Sintetis Berbeda)

| No | Nama File Target (`reports/testing/screenshots/`) | Profil Input Sintetis & Fokus Uji | Nilai Input Sintetis (Rencana) | Status & Catatan |
| --- | --- | --- | --- | --- |
| **1** | `01_input_sintetis_risiko_rendah.png` | **Profil Sintetis A (Cenderung Risiko Rendah):** Kebiasaan tidur cukup, beban SKS wajar, olahraga rutin, dukungan sosial baik. | `semester=4`, `beban_sks=18`, `jam_tidur=7.5`, `jam_kerja=0`, `jam_layar=4.0`, `olahraga_per_minggu=3`, `dukungan_sosial=4`, `ipk=3.65` | `[BELUM DIAMBIL — tunggu model final]` |
| **2** | `02_input_sintetis_risiko_sedang.png` | **Profil Sintetis B (Cenderung Risiko Sedang):** Jam layar dan beban studi/kerja menengah dengan waktu tidur sedang. | `semester=5`, `beban_sks=20`, `jam_tidur=6.0`, `jam_kerja=8`, `jam_layar=8.5`, `olahraga_per_minggu=1`, `dukungan_sosial=3`, `ipk=3.15` | `[BELUM DIAMBIL — tunggu model final]` |
| **3** | `03_input_sintetis_risiko_tinggi.png` | **Profil Sintetis C (Cenderung Risiko Tinggi):** Tekanan tinggi (tidur kurang, jam layar/kerja tinggi, dukungan sosial rendah) untuk menguji kategori `"tinggi"`. | `semester=7`, `beban_sks=22`, `jam_tidur=4.0`, `jam_kerja=16`, `jam_layar=13.0`, `olahraga_per_minggu=0`, `dukungan_sosial=1`, `ipk=2.45` | `[BELUM DIAMBIL — tunggu model final]` |
| **4** | `04_prioritas_konselor_dan_log_anonim.png` *(Opsional)* | **Tampilan Antrean `/prioritas` & Cuplikan Log:** Verifikasi kasus `"tinggi"` masuk antrean terurut dengan `respondent_id` acak tanpa identitas. | Menggunakan hasil submisi Profil Sintetis C pada sesi akun uji konselor. | `[BELUM DIAMBIL — tunggu AE-02 & model final]` |

---

## 3. Ringkasan Eksekusi & Tanda Tangan Verifikasi

* **Tanggal Eksekusi Pengujian:** `[ISI TANGGAL EKSEKUSI]`
* **Versi Artefak Model yang Diuji:** `[ISI VERSI / HASH MODEL FINAL DARI ME-05/ME-06]`
* **Hasil Pengujian Otomatis (`pytest`):** `[ISI HASIL AKHIR, mis. XXX passed]`
* **Pemeriksa QA (`QA-03` & `QA-04`):** Najla Mutiara Thamrin
* **Rekan Uji Integrasi (`QA-04`):** Fajar Rizky Kurniawan
