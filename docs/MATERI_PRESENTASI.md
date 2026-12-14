# Materi Presentasi Mindly

Durasi: 10 menit presentasi + 5 menit tanya jawab. Gunakan 11 slide. Angka evaluasi
berasal dari artefak model dan data yang dipakai seluruhnya sintetis.

---

## Slide 1 - Judul

**Mindly: Sistem Pendukung Prioritas Tawaran Konseling Mahasiswa**

- Better Mind, Better Life
- Kelompok 2 - Artificial Intelligence
- S1 Informatika, Fakultas Teknik, Universitas Negeri Padang
- Muhammad Salman Alfarisi, Annisa Apriliyanty Balqis, Firdaus Saputra,
  Fajar Rizky Kurniawan, Najla Mutiara Thamrin

**Narasi:** Mindly adalah prototipe untuk membantu konselor memprioritaskan tawaran
dukungan. Ini bukan alat diagnosis dan bukan pengganti konselor.

---

## Slide 2 - Masalah dan tujuan

- Konselor perlu meninjau banyak kuesioner dengan waktu terbatas.
- Risiko stres tidak boleh dijadikan dasar sanksi atau keputusan akademik.
- Tujuan: mengelompokkan risiko menjadi rendah, sedang, dan tinggi agar konselor dapat
  meninjau tawaran dukungan lebih awal.
- Keputusan akhir selalu oleh konselor; mahasiswa bebas menolak konseling.

**Narasi:** Fokus kami adalah prioritas tawaran dukungan sukarela, bukan pemberian label
klinis kepada mahasiswa.

---

## Slide 3 - Data dan fitur

- Dataset sintetis: 800 baris, seed 2, berdasarkan formula dosen.
- Delapan fitur: semester, beban SKS, jam tidur, jam kerja, jam layar, olahraga per minggu,
  dukungan sosial, dan IPK.
- Label target: rendah, sedang, tinggi.
- Gender tidak menjadi fitur model; hanya dipakai terpisah untuk audit fairness offline.

**Narasi:** Karena data sintetis, hasil tidak membuktikan performa pada mahasiswa nyata
atau validitas klinis.

---

## Slide 4 - Metode machine learning

- Split stratified 80/20: 640 data latih dan 160 holdout, seed 42.
- Empat kandidat: DummyClassifier, Logistic Regression, Random Forest, dan MLP.
- Seleksi model memakai stratified 5-fold CV hanya pada data latih.
- StandardScaler berada di dalam pipeline; holdout tidak dipakai untuk tuning.
- Kandidat final: Logistic Regression, C=1.0, class_weight=balanced, argmax.

**Narasi:** Pemisahan ini mencegah kebocoran data. Evaluasi holdout dilakukan setelah
konfigurasi kandidat dibekukan.

---

## Slide 5 - Hasil perbandingan dan perbaikan

| Kandidat CV latih | Macro F1 | Recall tinggi |
|---|---:|---:|
| DummyClassifier | 0.1968 | 0.0000 |
| Logistic Regression | 0.7095 | 0.7893 |
| Random Forest | 0.6596 | 0.6910 |
| MLP | 0.6939 | 0.6750 |

- GridSearchCV menaikkan Macro F1 CV menjadi 0.7101, tetapi recall tinggi tidak naik.
- Threshold 0.35 menaikkan recall OOF menjadi 0.8780, tetapi Macro F1 dan precision turun.
- Threshold 0.35 bersifat eksploratif; tidak dipakai sebagai konfigurasi final.

**Narasi:** Kami memilih model berdasarkan trade-off CV dan tidak memilih threshold hanya
untuk mengejar recall yang terlihat lebih tinggi pada data yang sama.

---

## Slide 6 - Evaluasi final holdout

- Holdout sintetis: 160 sampel, sekali evaluasi pada kandidat final yang dibekukan.
- Accuracy: 0.7188; Macro F1: 0.7094; ROC-AUC OVR macro: 0.8823.
- Recall kelas tinggi: 0.7742; belum mencapai target proyek 0.80.
- Precision/F1 kelas tinggi: 0.6154 / 0.6857.
- Kasus aktual tinggi diprediksi rendah: 0; diprediksi sedang: 7.

**Narasi:** Hasil cukup menjanjikan untuk prototipe pendidikan, tetapi target recall tinggi
belum tercapai. Karena itu sistem tidak boleh dipakai tanpa tinjauan manusia.

---

## Slide 7 - Confusion matrix dan analisis kesalahan

Urutan kelas: rendah, sedang, tinggi.

| Aktual / Prediksi | Rendah | Sedang | Tinggi |
|---|---:|---:|---:|
| Rendah | 55 | 12 | 0 |
| Sedang | 11 | 36 | 15 |
| Tinggi | 0 | 7 | 24 |

- Kesalahan dua arah terbesar: rendah dan sedang (23), lalu sedang dan tinggi (22).
- Tujuh kasus tinggi diprediksi sedang berisiko terlambat mendapat tawaran dukungan.
- Lima belas kasus sedang diprediksi tinggi menambah beban peninjauan konselor.

**Narasi:** Error ini menjelaskan mengapa prediksi dipakai untuk memprioritaskan, bukan
untuk membuat keputusan otomatis.

---

## Slide 8 - Aplikasi dan alur pengguna

1. Mahasiswa mengisi delapan indikator dan menyetujui consent eksplisit.
2. Sistem memvalidasi input, menjalankan inferensi, lalu menampilkan hasil non-diagnosis.
3. Kasus tinggi masuk antrean terpisah untuk konselor berwenang.
4. Konselor login dan meninjau antrean berdasarkan probabilitas risiko tinggi.

- Proteksi: CSRF, sesi autentikasi, validasi input, no-store, dan log audit minimal.
- Chatbot RAG/LLM terpisah dari screening dan tidak menerima data screening atau identitas.

**Narasi:** Sistem dibangun sebagai satu aplikasi Flask lokal. Model dimuat untuk serving;
pelatihan tidak berjalan saat request pengguna.

---

## Slide 9 - Fairness, privasi, dan etika

- Audit offline recall tinggi: L = 0.7895 (n=90, positif=19); P = 0.7500
  (n=70, positif=12).
- Selisih recall: 0.0395; rasio: 0.95. Ini bukan bukti fairness pada populasi nyata.
- Tidak menyimpan nama, NIM, email, nomor telepon, gender, atau jawaban kuesioner mentah.
- Data nyata dilarang sebelum persetujuan tata kelola dan institusional tersedia.
- Dilarang untuk diagnosis, sanksi akademik, penolakan bantuan, atau keputusan otomatis.

**Narasi:** UUID dan pemisahan tabel mengurangi risiko, tetapi bukan jaminan anonimitas
mutlak. Risiko identifikasi ulang tetap perlu dikelola.

---

## Slide 10 - Kontribusi tim dan bukti

| Anggota | Kontribusi utama |
|---|---|
| Salman | Kontrak, integrasi, chatbot, konfigurasi runtime |
| Annisa | Dataset sintetis, validasi, EDA, knowledge base publik |
| Firdaus | Eksperimen model, evaluasi, visualisasi, indeks RAG |
| Fajar | UI screening, autentikasi konselor, antrean, chatbot UI |
| Najla | QA, audit fairness, etika, checklist dan bukti uji |

**Narasi:** Bukti teknis dan commit tiap anggota dicatat di docs/LOGBOOK.md. Setiap anggota
menjelaskan bagian yang dikerjakan saat presentasi.

---

## Slide 11 - Kesimpulan dan pengembangan

- Mindly menghasilkan model baseline operasional dengan Macro F1 holdout 0.7094.
- Target recall kelas tinggi 0.80 belum tercapai; hasil tidak boleh dibaca sebagai diagnosis.
- Nilai utama prototipe: alur screening terkontrol, antrean konselor, evaluasi reproducible,
  dan batas etika/privasi yang eksplisit.
- Pengembangan berikutnya: tata kelola data nyata, validasi eksternal, peningkatan recall
  tanpa leakage, dan review konselor atas kebutuhan operasional.

**Penutup:** Mindly membantu konselor menentukan urutan peninjauan, bukan menggantikan
keputusan manusia.

---

## Pertanyaan yang mungkin muncul

**Mengapa memakai data sintetis?**
Untuk menjaga privasi dan memenuhi batas proyek sebelum data nyata memiliki persetujuan
tata kelola. Konsekuensinya, hasil belum dapat digeneralisasi ke populasi nyata.

**Mengapa recall tinggi di bawah target?**
Holdout final mencatat 0.7742. Kami melaporkan angka ini apa adanya dan tidak melakukan
tuning ulang menggunakan holdout.

**Mengapa tidak memakai threshold 0.35?**
Recall OOF memang naik, tetapi Macro F1 dan precision turun. Threshold dipilih pada data OOF
yang sama sehingga evaluasinya bias dan tidak digunakan sebagai hasil final.

**Apakah chatbot memberi diagnosis?**
Tidak. Chatbot hanya percakapan umum/KB publik, menerapkan guardrail, dan tidak menerima
data screening, identitas, atau catatan konseling.

## Rujukan internal untuk pembicara

- reports/model/model_card.md
- reports/model/analisis_error_me07.md
- reports/ethics/etika_fairness_qa_01_qa_02.md
- reports/testing/qa_checklist_and_scenarios.md
- docs/ETHICS.md

