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
| **Penggunaan di Luar Tujuan** | **Bukan alat diagnosis** klinis/medis/psikologis. Dilarang menjadi dasar sanksi atau penilaian akademik, penolakan bantuan, pelabelan publik, maupun keputusan otomatis tanpa tinjauan konselor. |
| **Status Validasi** | **Prototipe sintetis — belum tervalidasi secara klinis.** Hanya digunakan untuk demonstrasi akademik; data nyata tidak dikumpulkan sebelum tata kelola disetujui. |
| **Dataset & Pembagian** | 800 baris data sintetis (`DATA_SEED = 2`; distribusi kelas: rendah 41,9%, sedang 38,9%, tinggi 19,2%).<br>**8 Fitur Input:** `semester`, `beban_sks`, `jam_tidur`, `jam_kerja`, `jam_layar`, `olahraga_per_minggu`, `dukungan_sosial`, `ipk`.<br>**Atribut Audit Offline:** `jenis_kelamin` (`L`/`P`) — *tidak digunakan sebagai fitur latih maupun input aplikasi*. |
| **Arsitektur & Parameter Kandidat yang Dievaluasi** | Kandidat ME-01/02 yang dibekukan sebelum holdout: `StandardScaler` + `LogisticRegression(class_weight="balanced", C=1.0, max_iter=1000)`. Strategi argmax (`high_risk_threshold = 1.0`). Threshold `0.35` hanya eksploratif dan tidak digunakan pada evaluasi final. |
| **Metode Validasi** | Split *stratified* 80/20 (`random_state = 42`); pemilihan ME-01/02 dengan *5-fold stratified CV* pada data latih. ME-03 memakai nested CV untuk tuning `C`; ME-04 menganalisis threshold dari OOF latih. Holdout 160 baris dievaluasi **satu kali** pada ME-06 setelah kandidat dibekukan. |
| **Metrik Target** | Recall kelas **"tinggi"** minimal `0,80` dan Macro F1 minimal `0,65`, sebagaimana target proyek. Ini target evaluasi, bukan klaim bahwa kandidat telah mencapainya. |
| **Hasil CV Latih — baseline ME-02** | Logistic Regression `C=1.0`, `class_weight="balanced"`: Macro F1 mean fold `0,709493`; recall tinggi mean fold `0,789333`; OOF Macro F1 `0,709996`; OOF recall tinggi `0,788618`; OOF precision tinggi `0,659864`; tinggi→rendah `1`. Hasil OOF bukan evaluasi holdout. |
| **Perbandingan ME-03** | GridSearchCV nested menghasilkan Macro F1 mean fold `0,710085` (+`0,000592` terhadap baseline) dengan recall tinggi mean fold sama `0,789333`; precision tinggi OOF turun `0,659864`→`0,655405`. Peningkatan kecil dan tidak menetapkan konfigurasi ekspor final. |
| **Threshold eksploratif ME-04** | Threshold `0,35`: OOF Macro F1 `0,681149`, recall tinggi `0,878049`, precision tinggi `0,577540`, tinggi→rendah `1`, tinggi→sedang `14`; argmax: `0,710511`, `0,788618`, `0,655405`, `1`, `25`. Pada threshold `0,35`, false positive tinggi dari rendah/sedang `3/76`, dibanding argmax `2/49`. Threshold dipilih dan diringkas pada OOF yang sama; metrik ini bias seleksi dan bukan estimasi generalisasi. |
| **Evaluasi Final Holdout ME-06 (160 sampel)** | Macro F1 `0,709389`; recall tinggi `0,774194` (target `0,80` **belum tercapai**); precision tinggi `0,615385`; F1 tinggi `0,685714`; tinggi→rendah `0`; tinggi→sedang `7`; ROC-AUC OVR macro `0,882250`. Evaluasi sekali pada kandidat yang dibekukan; bukan bukti klinis atau generalisasi dunia nyata. |
| **Confusion Matrix dan Distribusi Prediksi** | Urutan baris/kolom rendah, sedang, tinggi: `[[55,12,0],[11,36,15],[0,7,24]]`. Support aktual: rendah/sedang/tinggi `67/62/31`; jumlah prediksi: `66/55/39`. False positive tinggi dari rendah/sedang `0/15`. |
| **Classification Report Holdout (P/R/F1)** | Rendah `0,833333 / 0,820896 / 0,827068`; sedang `0,654545 / 0,580645 / 0,615385`; tinggi `0,615385 / 0,774194 / 0,685714`. Macro precision/recall/F1 `0,701088 / 0,725245 / 0,709389`; accuracy `0,718750`. |
| **Audit Fairness Gender (`QA-01`)** | *Recall* "tinggi" Laki-laki (`L`): `[ISI]` (`n = [ISI]`, positif `= [ISI]`)<br>*Recall* "tinggi" Perempuan (`P`): `[ISI]` (`n = [ISI]`, positif `= [ISI]`)<br>Selisih *recall* & catatan ketidakpastian: `[ISI]` *(Catatan: grup tanpa kasus positif wajib dilaporkan sebagai **tidak terdefinisi**)* |
| **Kontrol Privasi Terpasang** | Persetujuan eksplisit per sesi; bebas nama, NIM, email, dan gender pada aplikasi; jawaban mentah tidak disimpan permanen; identifikasi berbasis UUID acak; probabilitas disimpan pada tabel antrean terpisah khusus peran konselor. |
| **Dasar Hukum** | UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi & PP No. 33 Tahun 2026 (rincian pada [`docs/ETHICS.md`](../../docs/ETHICS.md); bukan klaim kepatuhan hukum). |

---

## 2. Keterbatasan Teknis & Metodologis

1. **Ketergantungan pada Data Sintetis:** Dataset dibangkitkan dengan generator/formula sintetis dan *noise* terkendali; distribusi serta hubungan fitur-label belum mewakili kompleksitas psikologis mahasiswa nyata dan belum tervalidasi klinis. Jangan membuat inferensi klinis atau kausal dari hasilnya.
2. **Batas Evaluasi:** Evaluasi holdout sintetis dilakukan satu kali pada kandidat yang dibekukan; recall tinggi `0,774194` belum mencapai target `0,80`. Hasil dari satu split sintetis tidak membuktikan generalisasi. Threshold `0,35` dipilih dan diringkas dari OOF yang sama, sehingga hasil threshold tersebut bias seleksi dan bukan metrik final.
3. **Cakupan Fitur Terbatas:** Delapan indikator kuesioner tidak mencakup riwayat medis, trauma, kondisi keluarga, maupun faktor psikososial mendalam lainnya.
4. **Risiko *False Negative* dan *False Positive*:** Kasus tinggi yang diprediksi rendah atau sedang dapat terlewat dari prioritas tawaran. Sebaliknya, false positive tinggi dapat menambah tawaran yang tidak diperlukan dan beban tinjauan konselor. Kedua jenis kesalahan harus ditinjau manusia; profil OOF sintetis tidak memprediksi dampak pada mahasiswa nyata.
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
| **Penyalahgunaan untuk keputusan** | Skor dianggap diagnosis atau dipakai untuk keputusan akademik. | Dilarang memakai model untuk diagnosis, penilaian/sanksi akademik, penolakan bantuan, atau keputusan otomatis. Setiap prioritas harus ditinjau konselor; tawaran konseling sukarela. | Batas penggunaan prototipe |
| **Paksaan Layanan** | Mahasiswa merasa diwajibkan mengikuti konseling. | Penawaran bersifat sukarela dan penolakan tidak berdampak pada nilai maupun status akademik. | Diterapkan pada alur |
| **Kegagalan Pelindungan Data** | Keterlambatan penanganan bila terjadi pelanggaran keamanan data. | Penyusunan SOP notifikasi tertulis maks. **3 x 24 jam** sesuai Pasal 46 UU PDP sebelum deployment nyata. | Belum diterapkan (Pra-produksi) |
| **Penyimpanan Tanpa Batas** | Penumpukan data sensitif melebihi masa kebutuhan layanan. | Penetapan jadwal retensi dan prosedur penghapusan teruji sesuai Pasal 42–44 UU PDP sebelum deployment nyata. | Belum diterapkan (Pra-produksi) |

---

## 4. Kontak dan Versi

* **Kontak Layanan Konseling Resmi:** `[ISI: dikonfigurasi dan diverifikasi pihak kampus; tim tidak mengarang kontak]`
* **Penanggung Jawab Model Card:** QA & Ethics Officer Kelompok 2 (Najla Mutiara Thamrin)
* **Versi Dokumen:** `v0.1-draft` (6 Desember 2026)
