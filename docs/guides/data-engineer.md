# Data Engineer — Annisa Apriliyanty Balqis

## Apa tugas saya?

Menyiapkan dataset sintetis, validasi, EDA dan dokumentasi yang bisa diulang
(DE-01–DE-03). Jaga formula dosen; jangan mengubah data demi skor model.
Kurasi knowledge base bersifat opsional setelah kebutuhan klasifikasi terpenuhi.

## Folder mana yang harus saya buka?

- `data/`: generate.py (generator/validator), preprocess.py dan analyze.py (EDA).
- `data/datasets/`: raw dan processed.
- `data/README.md`: asal data dan kontrak kolom.
- `shared/`, `docs/references/` dan `reports/data/`: kontrak, formula dan hasil EDA.

## Apa yang harus saya kerjakan terlebih dahulu?

1. Baca panduan Kelompok 2, kamus data dan `shared/features.py`.
2. Selesaikan generator: 800 baris, NumPy seed 2, formula dan urutan RNG persis
   referensi. UUID tidak boleh mengonsumsi RNG fitur.
3. Validasi kolom, nilai kosong, rentang, label dan ID unik sebelum menyerahkan CSV.
4. Buat EDA dari data aktual; simpan grafik di `reports/data/`. Dokumentasikan
   jumlah, distribusi kelas, checksum, versi library dan cara reproduksi.

Delapan fitur tetap: semester, beban_sks, jam_tidur, jam_kerja, jam_layar,
olahraga_per_minggu, dukungan_sosial, ipk. ID bukan fitur; gender hanya audit offline.

## Bagaimana menjalankan hasil pekerjaan saya?

Ikuti [setup](development.md), lalu dari root proyek:

```powershell
rtk proxy .venv/Scripts/python.exe -m data.generate
rtk proxy .venv/Scripts/python.exe -m data.analyze
rtk proxy .venv/Scripts/python.exe -m pytest tests/test_data.py -q
```

Generator, validator dan EDA tersedia. Keluaran default generator berada di
`data/datasets/raw/kuesioner_stres.csv`. EDA membuat grafik di `reports/data/` dan
memperbarui bagian otomatis README; tulis catatan manual di luar penanda `mindly-eda`.

## Apa yang harus saya serahkan kepada ketua?

Kode generator/validator/EDA, CSV sintetis lewat media tim yang disepakati,
checksum, laporan validasi, grafik aktual dan README/kamus data terbaru.
CSV sintetis yang ditinjau sudah dilacak Git; jangan unggah data nyata. Beri Firdaus data tervalidasi dan
skema yang sama. Sertakan task ID, perubahan, bukti eksekusi, kendala dan logbook;
jangan unggah identitas atau data responden nyata.
