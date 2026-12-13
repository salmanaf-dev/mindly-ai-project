# Visualisasi eksperimen Model Engineer

## Cara menjalankan

Dari root repository, gunakan environment proyek:

```powershell
.\.venv\Scripts\python.exe -m ai.ml.visualize_experiments
```

Linux:

```bash
.venv/bin/python -m ai.ml.visualize_experiments
```

Generator membaca ringkasan CSV/JSON lama di `reports/model/experiments/` dan
menulis PNG 300 DPI ke folder ini. Generator tidak menjalankan training, CV,
tuning, atau evaluasi. Ia tidak membaca dataset, model, maupun baris holdout.
Jika sumber hilang atau skemanya tidak cocok, generator berhenti dengan pesan
yang menyebut file/kolom bermasalah.

## Grafik

| File | Sumber | Arti dan batas interpretasi |
|---|---|---|
| `me02_perbandingan_model_cv.png` | `hasil_cv.csv`: rata-rata dan SD antar-fold Macro F1 serta recall tinggi | Membandingkan empat kandidat pada Stratified 5-Fold CV. SD bukan interval kepercayaan. |
| `me02_stabilitas_fold_cv.png` | `hasil_cv.csv`: Macro F1 dan recall tinggi pada fold 1–5 | Menunjukkan variasi skor per fold. Nomor fold hanya label split, bukan urutan waktu. |
| `me03_perbandingan_strategi.png` | `hasil_perbaikan.csv`: rata-rata dan SD antar-fold untuk empat strategi | Memperlihatkan trade-off strategi. Selisih kecil tidak boleh dianggap peningkatan praktis atau bukti generalisasi. |
| `me06_confusion_matrix_dan_metrik_kelas.png` | `hasil_evaluasi_final.json`: urutan kelas, confusion matrix, classification report | Menyajikan hitungan dan P/R/F1 per kelas dari evaluasi final tersimpan (160 sampel). Tidak ada rincian per sampel. |
| `me04_tradeoff_threshold_oof.png` | `hasil_threshold_comparison.csv`: threshold, Macro F1, recall dan precision tinggi | Perbandingan OOF training. Threshold 0,35 dipilih dan diringkas pada OOF yang sama, sehingga hasilnya eksploratif dan bias seleksi; bukan evaluasi final. |
| `me04_variasi_fold_threshold_oof.png` | Kolom `per_fold` pada `hasil_threshold_comparison.csv` untuk 1,00, 0,40, 0,35 | Memperlihatkan variasi Macro F1 dan recall tinggi antar outer fold; tidak mengukur performa final. |
| `me07_pasangan_kesalahan.png` | `hasil_analisis_error_pairs_me07.csv` dan jumlah sampel di `hasil_analisis_error_me07.json` | Memisahkan hitungan kesalahan training OOF dan holdout agregat. Panel tidak untuk membandingkan angka mentah secara langsung: ukuran dan prosedur datanya berbeda. |
| `me07_profil_fitur_high_missed_oof.png` | `hasil_analisis_error_profiles_me07.csv` | Median dan IQR fitur OOF untuk kelas tinggi yang dikenali dan yang diprediksi sedang. Nilai memakai unit asli tiap fitur; grup tinggi→rendah kecil disupresi. Ini deskripsi, bukan sebab-akibat atau profil holdout. |

## Batas penggunaan

Data eksperimen berasal dari dataset sintetis. OOF adalah ringkasan prediksi
training; prosedur nested CV ME-04 memilih `C` per outer fold. Holdout ME-06
hanya tersedia dalam bentuk agregat dan tidak dievaluasi ulang oleh generator.
Grafik tidak membuktikan validitas klinis, fairness, atau generalisasi ke
mahasiswa nyata. Sistem bukan alat diagnosis dan bukan dasar keputusan akademik.

## Dependency

Generator memakai Matplotlib dan NumPy yang sudah dipatok di `requirements.txt`,
serta modul standard library Python. Tidak ada dependency tambahan.
