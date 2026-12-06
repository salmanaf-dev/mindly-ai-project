# Audit Visual PNG Model Engineer

Pemeriksaan dilakukan pada delapan PNG yang sudah dihasilkan. Generator visualisasi tidak dijalankan pada tahap ini.

## Ringkasan

- PNG diperiksa: 8; seluruhnya berhasil dibuka dan lolos pemeriksaan struktur PNG Pillow.
- Resolusi metadata yang terbaca ditargetkan sekitar 300 DPI; ukuran piksel dicatat di tabel berikut.
- Pemeriksaan piksel menemukan konten non-putih pada setiap gambar; tidak ada gambar serba putih/kosong berdasarkan heuristik ambang 1%.
- Batas konten diperiksa dari bounding box piksel non-putih. Ini hanya indikator kemungkinan clipping; bukan pengenal teks atau pemeriksa layout tipografis.
- Contact sheet memakai thumbnail untuk inspeksi cepat; thumbnail tidak ditujukan untuk pengukuran angka atau penggunaan sebagai grafik laporan.

## Per-file

| File | Dimensi | DPI | Area non-putih | Jarak konten ke tepi (L/T/R/B, px) | Catatan otomatis |
|---|---:|---:|---:|---:|---|
| `me02_perbandingan_model_cv.png` | 3566 × 1631 | 300.00 × 300.00 | 27.4% | 30, 34, 32, 35 | tidak ada indikator clipping tepi |
| `me02_stabilitas_fold_cv.png` | 3570 × 1631 | 300.00 × 300.00 | 3.4% | 30, 35, 27, 40 | tidak ada indikator clipping tepi |
| `me03_perbandingan_strategi.png` | 3564 × 1631 | 300.00 × 300.00 | 33.0% | 30, 34, 32, 35 | tidak ada indikator clipping tepi |
| `me06_confusion_matrix_dan_metrik_kelas.png` | 3268 × 1631 | 300.00 × 300.00 | 38.3% | 30, 30, 27, 31 | tidak ada indikator clipping tepi |
| `me04_tradeoff_threshold_oof.png` | 4163 × 1425 | 300.00 × 300.00 | 5.6% | 30, 34, 30, 31 | tidak ada indikator clipping tepi |
| `me04_variasi_fold_threshold_oof.png` | 3270 × 1484 | 300.00 × 300.00 | 3.6% | 30, 30, 27, 40 | tidak ada indikator clipping tepi |
| `me07_pasangan_kesalahan.png` | 3559 × 1719 | 300.00 × 300.00 | 26.9% | 30, 34, 26, 32 | tidak ada indikator clipping tepi |
| `me07_profil_fitur_high_missed_oof.png` | 4188 × 2244 | 300.00 × 300.00 | 4.7% | 28, 34, 33, 38 | tidak ada indikator clipping tepi |

## Batasan audit

- Pillow memverifikasi file dan metadata raster, serta menghitung area piksel. Metode ini tidak dapat memastikan keterbacaan teks pada ukuran cetak, mendeteksi tumpang tindih semantik antara judul/legenda/label, atau membuktikan bahwa semua angka cocok dengan sumber data.
- Contact sheet dan inspeksi visual thumbnail membantu menemukan masalah layout besar. Grafik kompleks perlu dibuka pada ukuran penuh sebelum dimasukkan ke laporan akademik.
- Tidak ada artefak eksperimen JSON/CSV yang dibaca atau diubah untuk audit ini; PNG asli tidak diubah.
