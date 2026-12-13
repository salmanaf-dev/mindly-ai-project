# Kerangka Pengujian Aplikasi & Bukti Serahan (`QA-03` & `QA-04`) — Mindly

> **Status Dokumen:** FINAL — Verifikasi Aplikasi Utama (QA-03 & QA-04) Selaras dengan Laporan Teknis L6 
> **Penanggung Jawab:** Najla Mutiara Thamrin (`QA-03`), Najla Mutiara Thamrin + Fajar Rizky Kurniawan (`QA-04`)  
> **Lokasi Bukti Tangkapan Layar:** `reports/testing/screenshots/` (serta `Gambar 5.4a`–`5.4f` pada Laporan Teknis)  
> **Aturan Privasi Pengujian:** Seluruh pengujian aplikasi dan tangkapan layar **wajib menggunakan 100% data sintetis** dan **bebas dari identitas pribadi** (tanpa nama, NIM, email, nomor telepon, maupun kredensial pribadi).

---

## 1. Daftar Skenario Uji Aplikasi & Regresi Privasi (`QA-03`)

| No | Nama Skenario | Tujuan & Kriteria Penerimaan | Langkah Singkat Pengujian | Hasil Aktual (`PASS`/`FAIL`/`BELUM DIUJI`) & Catatan Bukti |
| --- | --- | --- | --- | --- |
| **1** | **Alur *Screening* Normal & Klasifikasi Risiko** | Menguji pengisian 8 fitur valid dan persetujuan eksplisit menghasilkan kategori (`rendah`/`sedang`/`tinggi`) dan probabilitas dari model final. | 1. Buka form *screening* dengan model final aktif (`ME06-FINAL-LOGREG-C1.0-BALANCED-ARGMAX`).<br>2. Centang persetujuan wajib.<br>3. Kirim kombinasi fitur sintetis yang valid.<br>4. Periksa respons, probabilitas 3 kelas, dan pernyataan non-diagnosis. | **PASS** — Terverifikasi pada profil berisiko tinggi (`100.0%` risiko tinggi; `0.0%` rendah/sedang) dan profil risiko rendah (`83.1%` rendah, `16.7%` sedang, `0.2%` tinggi) disertai pesan rujukan & non-diagnosis (`Gambar 5.4a` & `5.4b`). |
| **2** | **Validasi Input & Proteksi CSRF** | Memastikan input kosong/di luar rentang fitur serta permintaan tanpa token CSRF pada *endpoint* terkait ditolak (`HTTP 400`). | 1. Kirim *payload* dengan nilai di luar rentang (mis. `jam_tidur=30`) atau *field* kosong (`dukungan_sosial`).<br>2. Kirim `POST` ke `/screening`, `/login`, dan `/logout` tanpa `X-CSRFToken`.<br>3. Verifikasi penolakan dan integritas *state*. | **PASS (Validasi UI/Form & Smoke Test)** — Input di luar rentang (`jam_tidur=30`) dan kolom wajib kosong (`dukungan_sosial`) ditolak tanpa memproses prediksi (`Gambar 5.4c` & `5.4d`); penolakan `POST` tanpa `X-CSRFToken` terverifikasi melalui *smoke test* (`python run.py --smoke-test`). |
| **3** | **Antrean Prioritas Konselor (`/prioritas`) & Otorisasi** | Memastikan `/prioritas` menolak akses tanpa *login* (`401`/redirect), dan setelah *login* konselor menampilkan kasus `"tinggi"` secara terurut. | 1. Akses `/prioritas` tanpa sesi konselor.<br>2. *Login* menggunakan akun uji konselor lokal.<br>3. Periksa urutan antrean berdasarkan probabilitas risiko `"tinggi"` dan catatan tinjauan konselor. | **PASS** — Halaman `/prioritas` tampil setelah *login* sesi konselor dengan 6 entri responden anonim ber-UUID, terurut dari risiko tertinggi ke terendah (`Tinggi`: `100.0%`, `65.4%`, `58.9%`), serta menampilkan catatan *"Setiap hasil skrining perlu tinjauan konselor. Mahasiswa berhak menolak tawaran tanpa konsekuensi akademik."* (`Gambar 5.4f`). |
| **4** | **Regresi Privasi & Minimalisasi Data** | Memastikan setiap submisi menghasilkan ID anonim unik, tidak menyimpan identitas pribadi di `screening_audit` maupun `counselor_priority`, dan tidak membocorkan konteks ke LLM eksternal. | 1. Lakukan beberapa submisi sintetis.<br>2. Periksa skema & isi tabel `screening_audit` dan `counselor_priority` pada basis data SQLite.<br>3. Verifikasi tidak ada nama/NIM/email/jawaban mentah tersimpan. | **PASS** — Pemeriksaan basis data `instance/mindly.sqlite` membuktikan 5 entri di `screening_audit` dan 3 entri di `counselor_priority` hanya memuat UUID acak, *timestamp* (`created_at`), kategori, dan probabilitas tanpa nama maupun NIM (`Gambar 5.4e`). |
| **5** | **Pengujian *End-to-End* (E2E) di *Browser*** | Memastikan alur antarmuka di *browser* berjalan lancar dari pengisian kuesioner hingga tampilan hasil/antrean tanpa *error* tampilan atau konsol. | 1. Jalankan aplikasi lokal (`python run.py`) dan buka di *browser* (`127.0.0.1:5000`).<br>2. Uji alur pengisian form 3 langkah, peringatan validasi UI, hasil *screening*, dan navigasi konselor.<br>3. Periksa tidak ada galat pada tampilan maupun konsol. | **PASS** — Seluruh alur form *screening*, halaman hasil, validasi input, dan navigasi halaman `/prioritas` berjalan lancar di *browser* lokal sesuai dokumentasi bukti `Gambar 5.4a`–`5.4f`. |

---

## 2. Daftar Bukti Tangkapan Layar & Log Tanpa Identitas (`QA-04`)

### Aturan Penamaan & Kebersihan Data

* Simpan seluruh tangkapan layar di folder `reports/testing/screenshots/`.
* Gunakan nilai input **100% sintetis** (bukan data mahasiswa nyata).
* Pastikan bilah alamat *browser*, nama tab, isi form, dan cuplikan log **tidak memuat informasi identitas pribadi** apa pun.

### Rekap Bukti Tangkapan Layar yang Dieksekusi

| No | Referensi Bukti / File Target (`reports/testing/screenshots/`) | Profil Input Sintetis & Fokus Uji | Nilai Input Sintetis yang Diuji | Status & Catatan |
| --- | --- | --- | --- | --- |
| **1** | `Gambar 5.4a` (`01_input_sintetis_risiko_tinggi.png`) | **Profil Sintetis A (Risiko Tinggi):** Tekanan tinggi (tidur kurang, SKS & jam kerja maksimal, dukungan sosial sangat rendah) untuk menguji kategori `"tinggi"`. | `jam_tidur=4`, `beban_sks=24`, `jam_kerja=24`, `dukungan_sosial=1` (serta parameter pendukung berisiko) | **SELESAI** — Muncul *Indikasi risiko tinggi* (`100.0%` risiko tinggi). |
| **2** | `Gambar 5.4b` (`02_input_sintetis_risiko_rendah.png`) | **Profil Sintetis B (Risiko Rendah):** Kebiasaan tidur cukup, olahraga rutin, dan dukungan sosial sangat baik. | `jam_tidur=8`, `olahraga_per_minggu=4`, `dukungan_sosial=5` (serta parameter pendukung sehat) | **SELESAI** — Muncul *Indikasi risiko rendah* (`83.1%` rendah, `16.7%` sedang, `0.2%` tinggi). |
| **3** | `Gambar 5.4c` & `5.4d` (`03_validasi_input_dan_field_kosong.png`) | **Validasi Input & Kolom Kosong:** Pengujian penolakan nilai di luar rentang (`jam_tidur=30`) dan kolom wajib kosong (`dukungan_sosial`). | `jam_tidur=30` (di luar rentang 3–10 jam); `dukungan_sosial` dikosongkan | **SELESAI** — Ditolak dengan pesan validasi UI tanpa menjalankan prediksi. |
| **4** | `Gambar 5.4e` & `5.4f` (`04_prioritas_konselor_dan_log_anonim.png`) | **Privasi Log SQLite & Antrean `/prioritas`:** Verifikasi tabel `screening_audit` & `counselor_priority` bebas PII serta tampilan antrean konselor ber-UUID. | 5 submisi sintetis pada `instance/mindly.sqlite` & sesi *login* konselor pada `/prioritas` | **SELESAI** — Hanya ID acak (UUID), waktu, kategori, dan probabilitas yang tersimpan/tampil; bebas nama/NIM. |

---

## 3. Ringkasan Eksekusi & Tanda Tangan Verifikasi

* **Tanggal Eksekusi Pengujian:** 7–13 Desember 2026
* **Versi Artefak Model yang Diuji:** `ME06-FINAL-LOGREG-C1.0-BALANCED-ARGMAX` (v1.0)
* **Hasil Pengujian Otomatis (`pytest` & `ruff` & `--smoke-test`):** `144 passed` (`pytest`), `All checks passed` (`ruff check`), `Smoke PASS` (`python run.py --smoke-test`)
* **Pemeriksa QA (`QA-03` & `QA-04`):** Najla Mutiara Thamrin
* **Rekan Uji Integrasi (`QA-04`):** Fajar Rizky Kurniawan