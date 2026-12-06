# ME-07 — Analisis Kesalahan

## Cakupan dan metode

Analisis holdout di bawah ini hanya membaca confusion matrix dan metrik agregat yang tersimpan dari ME-06. Tidak ada data holdout mentah atau prediksi per sampel yang dibuka ulang. Profil fitur dan probabilitas memakai OOF training ME-04 yang tersimpan. OOF tersebut berasal dari nested CV dengan nilai `C` terpilih per outer fold (1.0, 0.1, 1.0, 0.5, 1.0), sehingga bukan OOF dari satu model final tetap `C=1.0`.

Urutan kelas adalah rendah, sedang, tinggi. Fingerprint training sesuai artefak ME-01/02/04/06. Matriks OOF yang diturunkan dari probabilitas tersimpan cocok dengan matriks threshold 1.0 ME-04. Profil fitur diringkas secara agregat; kelompok dengan kurang dari lima baris tidak diberi statistik fitur atau probabilitas.

## Hasil final ME-06 — agregat tersimpan

| Aktual → prediksi | Jumlah |
| --- | ---: |
| Rendah → sedang | 12 |
| Rendah → tinggi | 0 |
| Sedang → rendah | 11 |
| Sedang → tinggi | 15 |
| Tinggi → rendah | 0 |
| Tinggi → sedang | 7 |

Pasangan dua arah terbanyak adalah rendah↔sedang (23), disusul sedang↔tinggi (22). Ada tujuh sampel aktual tinggi yang diprediksi sedang dan tidak ada yang diprediksi rendah pada holdout tersimpan. Nilai Macro F1 final adalah 0.709389, recall tinggi 0.774194, dan precision tinggi 0.615385; target recall tinggi 0.80 belum tercapai. Kesalahan sedang→tinggi (15) merupakan false positive tinggi yang paling banyak, sedangkan rendah→tinggi berjumlah 0. Karena artefak ME-06 tidak memuat informasi per sampel, profil fitur holdout tidak tersedia.

## Pola eksploratif ME-04 training OOF

OOF menghasilkan matriks `[[214, 52, 2], [54, 146, 49], [1, 25, 97]]` dengan urutan kelas rendah, sedang, tinggi. Pasangan tertukar terbanyak adalah rendah↔sedang (106), lalu sedang↔tinggi (74); rendah↔tinggi berjumlah 3. Kesalahan terarah terbanyak adalah sedang→rendah (54), rendah→sedang (52), dan sedang→tinggi (49). Untuk aktual tinggi, terdapat 25 prediksi sedang dan 1 prediksi rendah.

Di antara 25 kasus tinggi→sedang OOF dan 97 kasus tinggi yang benar diprediksi tinggi, median tidur adalah 6.2 berbanding 5.2 jam, median dukungan sosial 3 berbanding 2, median beban SKS 18 berbanding 21, dan median jam layar 6.5 berbanding 7.7. Median IPK masing-masing 3.04 dan 3.13; median semester 3 dan 4. Perbedaan ini bersifat deskriptif dan sebaran antarkelompok dapat bertumpang tindih. Profil tinggi→rendah hanya berisi satu kasus, maka statistik kelompok tersebut disembunyikan.

Rata-rata probabilitas kelas benar pada kasus tinggi→sedang adalah 0.283, dibanding 0.796 pada kasus tinggi yang benar. Margin rata-rata dua probabilitas teratas masing-masing 0.293 dan 0.602. Pada semua sampel salah, top probability rata-rata 0.634 dan entropi 0.755; pada sampel benar nilainya 0.733 dan 0.594. Ini konsisten dengan skor OOF yang lebih tidak pasti untuk sebagian kesalahan, tetapi tidak membuktikan overlap populasi atau menjelaskan sebab kesalahan.

CSV profil memuat statistik mean, median, simpangan baku, kuartil, dan jumlah sampel untuk delapan fitur kontrak pada grup benar, salah, tinggi benar, tinggi→sedang, serta tinggi→rendah (disupresi untuk grup kecil). CSV pasangan menampilkan arah kesalahan OOF dan agregat holdout secara berdampingan.

## Implikasi dan batas penggunaan

Pola agregat paling sesuai dengan kebingungan terutama antara kelas yang berdekatan, sementara probabilitas OOF yang lebih tidak tegas pada beberapa kasus mendukung kemungkinan ketidakpastian model. Keterbatasan fitur juga mungkin berperan, tetapi artefak ini tidak dapat mengidentifikasi penyebab. Dataset sintetis tidak mewakili bukti klinis atau kinerja pada mahasiswa nyata.

Recall tinggi holdout berada di bawah target, dan tujuh kasus tinggi masuk kelas sedang. Karena itu, model tidak boleh menjadi satu-satunya penyaring atau dasar untuk menolak dukungan. Hasil tinggi dapat membantu staf memprioritaskan tawaran dukungan dengan tinjauan manusia; false positive dapat menambah beban tindak lanjut, sementara false negative dapat menunda penawaran dukungan. Model bukan alat diagnosis dan tidak boleh digunakan untuk keputusan akademik. Tidak ada klaim kausal, fairness, atau generalisasi dunia nyata.

## Artefak rinci

- [`hasil_analisis_error_me07.json`](experiments/hasil_analisis_error_me07.json) — metadata, matriks dan metrik agregat ME-06 yang tersimpan, arah kesalahan, profil, fingerprint, serta batas interpretasi.
- [`hasil_analisis_error_pairs_me07.csv`](experiments/hasil_analisis_error_pairs_me07.csv) — jumlah kesalahan per arah untuk OOF dan holdout agregat.
- [`hasil_analisis_error_profiles_me07.csv`](experiments/hasil_analisis_error_profiles_me07.csv) — statistik fitur agregat dari OOF saja.
