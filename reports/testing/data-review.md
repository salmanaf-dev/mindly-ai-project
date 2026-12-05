# Review data dan perbaikan DE-02/DE-03 — 6 Desember 2026

Baseline development: d86b353 (generator/validator/EDA ec9c080, CSV d86b353).
Perbaikan dibantu Codex atas instruksi Salman; bukan bukti pekerjaan anggota lain.

- Formula dan urutan RNG dibandingkan dengan Panduan Kelompok 2 §7: cocok.
- CSV sintetis: 800 baris; rendah 335, sedang 311, tinggi 154.
- Generator diuji terhadap CSV yang ditinjau; UUID v4 unik, fitur/label tetap sama.
- Validator memakai kontrak bersama dan menolak pecahan, bool, string pada fitur integer.
- Input dengan kolom hilang/identitas tambahan, ID duplikat, label/gender salah,
  NaN dan nilai di luar rentang ditolak; indeks baris teks tetap memberi pesan validasi.
- EDA mempertahankan catatan sebelum/sesudah bagian otomatis, tidak menggandakan
  ringkasan pada eksekusi ulang; penanda tidak valid tidak mengubah README.
- Tiga grafik diuji dalam direktori sementara, tanpa mengganti aset tim.

Verifikasi lokal: `python -m pytest -q` **119 passed**;
`python -m ruff check .` lulus; `python run.py --smoke-test` lulus.
56 tautan Markdown lokal valid. Urutan import dan panjang baris tidak diwajibkan;
formatter opsional sesuai permintaan pengguna. CI remote diverifikasi terpisah sebelum merge.

Tidak ada perubahan formula, model, endpoint, data mahasiswa nyata atau rahasia.
Model terlatih, eksperimen, audit fairness serta uji browser tetap tugas terpisah.
