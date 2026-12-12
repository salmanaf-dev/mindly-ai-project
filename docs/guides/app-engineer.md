# App Engineer — Fajar Rizky Kurniawan

## Apa tugas saya?

Mengembangkan halaman screening, hasil, login dan antrean konselor; menjaga
validasi, CSRF, autentikasi, SQLite dan integrasi model (AE-01–AE-04).
Satu server Flask melayani web dan API. CSS biasa, JavaScript native, dan runtime
Tailwind yang sudah dibundel disajikan langsung oleh Flask; tidak ada Node.js, npm,
CDN, atau build aset saat runtime.

## Folder mana yang harus saya buka?

- `app/templates/`: base.html, components dan halaman langsung di folder templates.
- `app/static/`: css/global.css dan CSS tiap halaman, js/screening.js dan assets.
- `app/`: config.py, routes/, services/ dan database.py.
- `docs/API.md` (kontrak API dan model), `shared/` dan
  `tests/test_api.py`: kontrak serta tes integrasi.

## Apa yang harus saya kerjakan terlebih dahulu?

1. Jalankan aplikasi; periksa form tiga langkah, tampilan mobile, keyboard,
   pesan validasi dan alur login/logout.
2. Pertahankan delapan fitur, consent eksplisit dan CSRF. Antrean hanya konselor.
3. Setelah Firdaus menyerahkan artefak, pasang model/metadata dan restart server.
   Model dimuat sekali per proses; jangan melatih saat startup atau request.
4. Gunakan kontak konseling terverifikasi; lanjutkan hardening login dan retensi
   sesuai backlog. Alur kontak mahasiswa menunggu keputusan tata kelola.

Audit hanya menyimpan ID acak/waktu/kategori; probabilitas tinggi terpisah untuk
konselor. Jangan simpan jawaban mentah/identitas atau kirim screening ke LLM.

## Bagaimana menjalankan hasil pekerjaan saya?

Selesaikan [setup dan konfigurasi akun](development.md), lalu dari root proyek:

```powershell
rtk proxy .venv/Scripts/python.exe run.py --setup
rtk proxy .venv/Scripts/python.exe run.py
```

Buka http://127.0.0.1:5000. Edit global.css atau CSS halaman langsung, lalu muat ulang browser.
Tanpa artefak, submit valid harus menghasilkan 503 terkontrol. Di terminal lain:

```powershell
rtk proxy .venv/Scripts/python.exe -m pytest tests/test_api.py -q
rtk proxy .venv/Scripts/python.exe run.py --smoke-test
```

## Apa yang harus saya serahkan kepada ketua?

Kode web/API, perubahan konfigurasi tanpa rahasia, bukti tes dan pemeriksaan
browser/mobile, cara demo konselor serta kendala. Koordinasikan minimal tiga
screenshot skenario sintetis berbeda dengan Najla di `reports/testing/screenshots/`.
Sertakan task ID dan logbook. Jangan menyerahkan secret.key, password, .env atau
database berisi data pribadi. Halaman /chatbot hanya status; percakapan belum dibuka.
