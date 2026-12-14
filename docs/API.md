# Kontrak API v0.1

Semua respons `Cache-Control: no-store`. Session cookie HttpOnly, SameSite=Lax,
30 menit; aktifkan Secure saat HTTPS. Semua POST wajib token CSRF dari GET
`/screening` atau `/login`, menggunakan cookie session yang sama.
Token HTML `<meta name="csrf-token">`; JSON memakai header `X-CSRFToken`;
form memakai field `csrf_token`. Tidak ada pengecualian CSRF untuk JSON.

| Method | Path | Perilaku |
|---|---|---|
| GET | / | Landing, privasi, CTA |
| GET | /screening | Form tiga bagian, consent dan token |
| GET | /chatbot | Halaman dukungan mental wellbeing berbasis KB publik yang ditinjau |
| POST | /api/chatbot | JSON `{"question":"..."}`; CSRF wajib; prompt membatasi jawaban pada curhatan, mental wellbeing, dan layanan dukungan kampus; KB dipakai bila cocok dan respons bersitasi |
| POST | /screening | JSON atau form; validasi delapan fitur; inferensi; log minimal |
| GET, POST | /login | Login konselor terprovisi; gagal 401, berhasil redirect 302 |
| POST | /logout | Hapus sesi konselor; CSRF wajib; redirect 302 |
| GET | /prioritas | 401 tanpa role konselor; tabel tinggi terurut p tinggi turun |
| GET | /health | 200 `{"status":"ok","service":"mindly"}`; liveness, bukan kesiapan model |

Contoh request JSON (nilai ilustrasi, bukan responden nyata):

```json
{"semester":4,"beban_sks":22,"jam_tidur":5.0,"jam_kerja":8,"jam_layar":9.0,"olahraga_per_minggu":2,"dukungan_sosial":3,"ipk":3.4,"consent":true}
```

JSON wajib angka; boolean ditolak sebagai angka; nilai integral seperti 4.0 boleh
untuk fitur integer. Tolak null, NaN/Infinity, string angka, pecahan integer,
field hilang/tambahan, gender, identitas, dan consent selain boolean true.
Form mengonversi angka string sebelum validasi dan hanya menerima consent `true`.

HTTP 200 JSON: `{"success":true,"data":{...}}` dengan respondent_id acak,
category rendah/sedang/tinggi, probabilities ketiga kelas, referral_message,
disclaimer, model_version, counselor_contact. Angka probabilitas berasal model,
bukan contoh statis. Form HTML mengembalikan halaman hasil privat.

Kesalahan JSON: `{"success":false,"error":"pesan aman"}`.
400 untuk input/consent/CSRF/JSON rusak, 401 untuk akses tanpa autentikasi,
403 disiapkan bagi larangan akses, 413 untuk payload melebihi 16 KiB,
503 untuk artefak model hilang/rusak/tidak cocok. Jangan menyimpan log jika model gagal.
HTML menampilkan pesan aman. Tidak mengirim lokasi model, password, atau request body pada error.

ID adalah pseudonim acak tanpa pemetaan identitas, bukan sarana mengambil hasil melalui URL publik.


---

# Kontrak artefak dan inferensi v0.1

Pemilik ekspor Firdaus; pemilik integrasi Fajar. Perubahan kontrak ditinjau Salman.

`ai/ml/artifacts/model.joblib` dan `ai/ml/artifacts/metadata.json` adalah artefak tepercaya
yang disimpan di repository untuk dipakai bersama oleh tim.
Joblib dapat mengeksekusi kode: jangan menerima unggahan atau artefak tak tepercaya.
Jika artefak tidak tersedia atau gagal divalidasi, starter mengembalikan 503.

Factory memuat artefak valid sekali ke cache per proses/path. Request memakai model
yang sama; tidak retrain atau reload tiap request. Restart server setelah ekspor/perubahan.
Inferensi murni di ai/ml/predict.py; wrapper Flask di
app/services/screening.py mempertahankan signature delapan fitur.

```json
{
  "model_name": "ISI_SETELAH_EKSPERIMEN",
  "model_version": "ISI_VERSI_NYATA",
  "feature_names": ["semester", "beban_sks", "jam_tidur", "jam_kerja", "jam_layar", "olahraga_per_minggu", "dukungan_sosial", "ipk"],
  "class_labels": ["ISI_SESUAI_CLASSES_"],
  "high_risk_threshold": "ISI_ANGKA_0_SAMPAI_1_DARI_OOF_LATIH",
  "training_dataset_type": "synthetic",
  "sklearn_version": "ISI_VERSI_AKTUAL",
  "experiment_reference": "ISI_ID_EKSPERIMEN_DAN_ARTEFAK_CV"
}
```

Template di atas sengaja **bukan metadata yang dapat dimuat**. `class_labels` harus
berisi tiga label aktual dalam urutan `model.classes_`; threshold angka finite,
bukan string. Versi sklearn harus sama dengan runtime. `feature_names` sama persis
dengan `FEATURE_NAMES`. Semua string wajib tidak kosong.
  
`predict_screening(features: dict) -> dict` mengembalikan category,
probabilities (rendah, sedang, tinggi), model_version. Frame input memakai urutan kontrak.
Probabilitas dipetakan melalui `classes_`, divalidasi finite, dalam [0,1], jumlah ~1.
Jika p(tinggi) >= high_risk_threshold, kategori tinggi; selain itu argmax seluruh kelas.
Tie memakai urutan classes_. Eksperimen wajib menerapkan aturan identik.

Pengujian fixture sengaja mengacak urutan kelas. Mock hanya berada di tests;
hasil fixture bukan bukti kualitas model. Ekspor atomik dan parity uji ulang TODO ME-05.

