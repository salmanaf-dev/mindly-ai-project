# Mindly

**Better Mind, Better Life.** Starter kit Kelompok 2, Universitas Negeri Padang,
S1 Informatika, Fakultas Teknik, mata kuliah Artificial Intelligence.
Proyek: klasifikasi multiclass tingkat risiko stres mahasiswa untuk prioritas
tawaran konseling. **Bukan diagnosis medis atau psikologis.** Data sintetis tidak
memberikan validasi klinis. Keikutsertaan dan konseling sukarela tanpa konsekuensi akademik.

Fondasi modular monolith empat lapis: halaman Jinja2/CSS/JS, Flask API,
inferensi scikit-learn, SQLite. CSRF, validasi, autentikasi, privasi log, CI dan
tes kontrak tersedia. Belum ada dataset, model terlatih, hasil eksperimen atau
laporan akademik selesai. POST screening valid mengembalikan **503** sampai
artefak tepercaya hasil eksperimen dipasang. Mock hanya digunakan tes.

## Mulai di Windows PowerShell

Prasyarat uv (menyiapkan Python3.12). Dependensi terkunci diuji pada Python3.12.13 Windows.
Remote proyek: https://github.com/manndev-af/tugas-akhir-ai-k2.git.
Perintah berikut memakai RTK sesuai aturan workspace. Jika tanpa RTK di mesin lain,
jalankan perintah yang sama dengan menghapus awalan `rtk proxy`.

```powershell
rtk proxy uv venv --python 3.12 .venv
rtk proxy uv pip install --python .venv/Scripts/python.exe -r requirements-dev.txt
rtk proxy .venv/Scripts/python.exe run.py --setup
rtk proxy .venv/Scripts/python.exe run.py
```

Buka http://127.0.0.1:5000. Ubah `MINDLY_PORT` pada `.env` untuk memakai port lain,
misalnya `MINDLY_PORT=8000`. Jika Python3.12 sudah terdaftar pada launcher Windows,
alternatif tanpa uv (launcher lokal sesi bootstrap belum mengenali versi ini):

```powershell
rtk proxy py -3.12 -m venv .venv
rtk proxy .venv/Scripts/python.exe -m pip install -r requirements-dev.txt
```

Setup membuat secret acak lokal dan DB `instance/mindly.sqlite` tanpa menghapus data.
Rahasia dan DB diabaikan Git. `.env.example` merupakan daftar variabel, **tidak
dimuat otomatis**; ekspor di shell. Untuk runtime cukup requirements.txt.

## Mulai di Linux

```bash
rtk proxy python3.12 -m venv .venv
rtk proxy .venv/bin/python -m pip install -r requirements-dev.txt
rtk proxy .venv/bin/python run.py --setup
rtk proxy .venv/bin/python run.py
```

Perintah Linux disiapkan untuk CI; eksekusi lokal bootstrap dilakukan di Windows.
CSS biasa disajikan langsung oleh Flask; tidak ada proses build aset.

## Akun konselor lokal

Tidak ada akun/password bawaan atau pendaftaran publik. Contoh PowerShell berikut
menghasilkan hash dari password yang diketik tersembunyi, hanya menyimpan hash
pada environment proses. Gunakan Python virtualenv. Mulai ulang aplikasi dari shell yang sama.

```powershell
$env:MINDLY_COUNSELOR_USERNAME = Read-Host 'Username konselor'
$env:MINDLY_COUNSELOR_PASSWORD_HASH = rtk proxy .venv/Scripts/python.exe -c "from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass('Password konselor: ')))"
$env:MINDLY_COUNSELOR_CONTACT = Read-Host 'Kontak konseling yang sudah diverifikasi'
rtk proxy .venv/Scripts/python.exe run.py
```

Linux:

```bash
read -r -p 'Username konselor: ' MINDLY_COUNSELOR_USERNAME
export MINDLY_COUNSELOR_USERNAME
export MINDLY_COUNSELOR_PASSWORD_HASH="$(rtk proxy .venv/bin/python -c 'from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass("Password konselor: ")))')"
read -r -p 'Kontak konseling terverifikasi: ' MINDLY_COUNSELOR_CONTACT
export MINDLY_COUNSELOR_CONTACT
rtk proxy .venv/bin/python run.py
```

Kontak belum diisi menampilkan pemberitahuan konfigurasi, bukan nomor rekaan.
Sesi 30 menit, HttpOnly dan SameSite=Lax. Untuk HTTPS set MINDLY_COOKIE_SECURE=1.
Fondasi hanya untuk pengembangan lokal sintetis; throttle login, provisioning produksi,
retensi/penghapusan, dan tata kelola data nyata masih tugas AE-03/04 serta QA-02.

## Development dan pemeriksaan

```powershell
rtk proxy .venv/Scripts/python.exe -m pytest -q
rtk proxy .venv/Scripts/python.exe -m ruff check .
rtk proxy .venv/Scripts/python.exe -m ruff format --check .
rtk proxy .venv/Scripts/python.exe run.py --smoke-test
```

Linux mengganti `.venv/Scripts/python.exe` dengan `.venv/bin/python`.
Edit langsung `app/static/css/global.css`; muat ulang browser untuk melihat perubahan.
JavaScript native dan runtime Tailwind yang sudah dibundel tetap di `app/static/js/`.
Tanpa Node.js, npm, CDN, atau build aset saat runtime.
CI GitHub Actions disiapkan; hasil eksekusi remote belum tersedia.

## Kontrak dan kepemilikan

- Delapan fitur dan batas: [kamus data](../../data/README.md),
  `shared/features.py`; ID/gender dikecualikan model.
- [API](../API.md): POST /screening wajib consent+CSRF, hasil200,
  input400, akses401/403, model503; GET /prioritas hanya konselor dan terurut probabilitas.
- [Model](../API.md): ai/ml/artifacts/model.joblib+metadata.json,
  `predict_screening(features: dict) -> dict`, kelas aktual classes_, threshold dari OOF latih.
- [Arsitektur](../ARCHITECTURE.md), [keputusan/konflik](../ARCHITECTURE.md),
  [traceability](../PROJECT.md), [pohon lengkap](../directory-tree.txt).

| Anggota | Kepemilikan utama |
|---|---|
| Muhammad Salman Alfarisi | Arsitektur, kontrak, CI, review, rencana dan rilis |
| Annisa Apriliyanty Balqis | data/, generator/validasi/EDA |
| Firdaus Saputra | ai/ml/, evaluasi/error analysis di evaluate.py, artifacts/ |
| Fajar Rizky Kurniawan | app/, UI/API/SQLite/auth/integrasi/demo |
| Najla Mutiara Thamrin | tests/, audit fairness di ai/ml/evaluate.py, etika/model card/QA |

TODO berisi ID, pemilik dan acceptance criteria. [Backlog](../TASKS.md)
menjelaskan dependensi dan pembagian tugas. Jangan menandai fitur selesai dari hasil mock.
Semua anggota wajib kode, commit asli, dokumentasi, logbook dan materi presentasi.

## Dokumen dan batas saat ini

Tiga PDF dosen termasuk Module6 adalah sumber primer; teks/checksum ada di [reference](../references/README.md).
Konflik matriks awal diselesaikan sementara memakai OOF latih; pemisahan log/antrean
serta perbedaan target recall masih perlu konfirmasi dosen. Test20% hanya sekali di akhir.
Formula data seed2 tidak boleh diganti tanpa keputusan tertulis.

Lihat [hasil bootstrap](../PROJECT.md), [bukti uji](../../reports/testing/starter-checks.md),
[rencana uji](../ARCHITECTURE.md), [etika](../ETHICS.md), [model card](../../reports/model/model_card.md),
[paket luaran](../PROJECT.md), [logbook](../LOGBOOK.md), dan [AI disclosure](../PROJECT.md).
Template progres1/2, charter, kontribusi dan kerangka laporan tersedia di docs/.

Deadline final **12 Desember 2026 23.59 WIB**, presentasi **14 Desember 2026**.
Laporan perlu Abstrak, Bab1–6, >=8 APA, repo/model card/kontribusi/AI disclosure;
slide8–12, video1–2 menit, README runnable dan tagv1.0 setelah QA.
Tidak ada push, publikasi, undangan collaborator, atau tag rilis pada bootstrap.

## Alur Git tim

`main` untuk hasil stabil. Anggota push pekerjaan langsung ke `development`; tidak perlu membuat
cabang fitur baru. Salman review dan merge PR dari `development` ke `main` setelah CI lulus.
Jangan push langsung ke `main`. Gunakan Conventional Commits dan template PR.

Clone pertama:

```powershell
rtk proxy git clone https://github.com/manndev-af/tugas-akhir-ai-k2.git
Set-Location tugas-akhir-ai-k2
rtk proxy git switch development
```

Sebelum mengedit, pastikan perubahan lokal sudah di-commit lalu tarik pembaruan:

```powershell
rtk proxy git pull --rebase origin development
```

Setelah mengerjakan task dan menjalankan pemeriksaan di atas:

```powershell
rtk proxy git add path/ke/file-yang-diubah
rtk proxy git commit -m "feat: deskripsi perubahan"
rtk proxy git pull --rebase origin development
rtk proxy git push origin development
```

Ganti path dan pesan commit sesuai pekerjaan. Jika rebase konflik, selesaikan konflik
dan jalankan `rtk proxy git rebase --continue`; minta bantuan ketua bila belum paham.
Jangan force push. Ketua membuka PR dengan base `main`, compare `development`,
memeriksa diff dan hasil CI sebelum merge. Setelah merge, anggota tarik pembaruan lagi.
Repositori Git proyek berdiri sendiri; jangan commit tugas kuliah dari folder induk.
