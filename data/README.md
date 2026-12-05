# Dokumentasi Dataset — Mindly (Klasifikasi Risiko Stres Mahasiswa)

## Sumber, Tipe Data, dan Seed
- **Sumber:** Data sintetis kuesioner mahasiswa (`data/generate.py` -> `data/datasets/raw/kuesioner_stres.csv`), tanpa data identitas pribadi (tanpa nama/NIM).
- **Tipe Data:** Dataset tabular sintetis hasil simulasi distribusi dan rumus skor risiko stres.
- **Seed:** `DATA_SEED = 2` (dengan UUID responden terpisah agar tidak memengaruhi *state* RNG).
- **Jumlah Baris:** `800` baris (`11` kolom).

## Jumlah per Kelas & Demografi
- **Jumlah per kelas (`risiko_stres`):** `{'rendah': 335, 'sedang': 311, 'tinggi': 154}`
- **Proporsi kelas (`risiko_stres`):** `{'rendah': 0.419, 'sedang': 0.389, 'tinggi': 0.192}`
- **Jumlah jenis kelamin (`jenis_kelamin`):** `{'P': 401, 'L': 399}`

## Kamus Data
| Kolom | Tipe Data | Rentang / Nilai | Keterangan |
| --- | --- | --- | --- |
| `id_responden` | string (UUID) | UUID v4 unik | ID anonim responden tanpa identitas pribadi. |
| `jenis_kelamin` | string | L, P | Jenis kelamin untuk audit fairness. |
| `semester` | int | 1 - 8 | Semester aktif mahasiswa. |
| `beban_sks` | int | 12 - 24 | Jumlah SKS yang diambil. |
| `jam_tidur` | float | 3.0 - 10.0 | Rata-rata jam tidur per hari. |
| `jam_kerja` | int | 0 - 24 | Jam kerja mingguan. |
| `jam_layar` | float | 1.0 - 16.0 | Rata-rata jam menatap layar per hari. |
| `olahraga_per_minggu` | int | 0 - 5 | Frekuensi olahraga per minggu. |
| `dukungan_sosial` | int | 1 - 5 | Skala dukungan sosial (1-5). |
| `ipk` | float | 1.50 - 4.00 | Indeks Prestasi Kumulatif. |
| `risiko_stres` | string | rendah, sedang, tinggi | Label tingkat risiko stres mahasiswa. |

## Grafik EDA Tersimpan
- `reports/data/class_counts.png`
- `reports/data/feature_distributions.png`
- `reports/data/factors_per_class.png`
