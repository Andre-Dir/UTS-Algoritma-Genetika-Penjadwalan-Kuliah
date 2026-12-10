# GENETICA — UTS Algoritma Genetika, Optimasi Penjadwalan Kuliah

Aplikasi berbasis **Python + Streamlit** untuk tugas UTS penjadwalan kuliah S-1 Teknik Informatika. Mempunyai UI dashboard gelap, grafik interaktif, eksperimen 10 run, tabel jadwal, validasi bentrok, unduhan Excel/CSV, dan kode Algoritma Genetika yang ditulis sendiri (tanpa DEAP atau PyGAD).

> **PENTING:** Aplikasi adalah model **SIMULASI**. Kapasitas ruang dan identitas beberapa kelas masih diasumsikan. Jadwal tanpa bentrok hanya terbukti dalam model ini, bukan jaminan tidak bentrok di dunia nyata.

## 1. Siapkan komputer

- Windows 10/11, **Python 3.10–3.13** sudah terpasang (saat instalasi centang **Add Python to PATH**).
- **VS Code** dan ekstensi **Python** (Microsoft).
- Koneksi internet saat **pertama kali** instal pustaka.

## 2. Jalankan melalui VS Code (Windows, cara paling mudah)

1. Ekstrak ZIP `UTS_AG_TI_VSCode.zip`.
2. Buka VS Code → **File → Open Folder** → pilih folder **UTS_AG_TI_VSCode** (yang berisi `app.py`).
3. Buka terminal VS Code dengan **Terminal → New Terminal** (`Ctrl`+`\``).
4. Jalankan perintah berikut satu per satu:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

5. Browser akan membuka `http://localhost:8501`. Jika tidak otomatis terbuka, ketik alamat tersebut di Chrome.

**Alternatif:** setelah diekstrak, klik dua kali **`Jalankan_Genetica.bat`** untuk membuat virtual environment, memasang pustaka, dan menjalankan aplikasi.

**Linux/Mac:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Jika terminal PowerShell tidak mengizinkan `Activate.ps1`, jalankan perintah dengan `.venv\Scripts\python.exe` seperti di atas; aktivasi tidak diperlukan.

## 3. Urutan mencoba aplikasi

1. **Beranda:** lihat statistik dataset dan alur AG.
2. **Dataset & Aturan:** periksa mata kuliah, dosen, ruang, slot, dan empat hard constraint.
3. **Optimasi AG:** pilih **⚡ Otomatis (Default)** dan **10 run • UTS**, lalu klik **Jalankan Optimasi Sekarang**. Mode **🛠️ Manual (Advanced)** tersedia jika ingin mengubah parameter atau operator.
4. **Jadwal Kuliah:** tampilkan hasil dan cek nilai bentrok (target 0). Filter menurut hari, kelas, atau ruang.
5. **Analisis Pengujian:** jelaskan hasil fitness 10 run, perbandingan seleksi, generasi solusi valid, serta durasi.
6. Klik **Download Hasil Excel** atau **Jadwal CSV** untuk menyimpan hasil.

**Catatan:** hasil sesi optimasi UI direset jika server aplikasi dimatikan dan dihidupkan lagi. Tetapi CSV/XLSX hasil eksekusi disimpan di folder `hasil/`.

### Dua mode konfigurasi

- **⚡ Otomatis (Default):** populasi **100**, generasi maksimal **350**, probabilitas crossover **0,85**, probabilitas mutasi per gen **0,09**, elitisme **2**, seed awal **101**. Parameter ditampilkan tanpa perlu diisi. Pada 10 run, metode bergantian (5 roulette + one-point, 5 tournament + uniform). Pada 1 run, memakai tournament + uniform.
- **🛠️ Manual (Advanced):** seluruh angka bisa disesuaikan dan kebijakan seleksi/crossover bisa dipilih. Pilihan 10 run dan 1 run tersedia pada **kedua** mode.
- Hasil ekspor Excel mencatat mode dan parameter yang dipakai agar pengujian dapat diulangi. Pergantian mode tidak otomatis menjalankan AG; klik **Jalankan Optimasi Sekarang**.

## 4. Struktur folder

```text
UTS_AG_TI_VSCode/
├── app.py                          # Antarmuka Streamlit
├── assets/
│   └── style.css                   # Tampilan / custom CSS
├── src/
│   ├── config_modes.py            # Preset Otomatis dan pemilihan operator
│   ├── genetic_timetable.py        # Algoritma Genetika murni Python
│   └── excel_export.py             # Pembuat XLSX dengan modul standar Python
├── data/
│   ├── Data_Mentah_Asli.xlsx       # Salinan data terbaru dari pengguna
│   ├── mata_kuliah.csv             # 20 mata kuliah & pengampu
│   ├── dosen.csv                   # 8 dosen
│   ├── ruangan.csv                 # 5 ruang, kapasitas simulasi
│   ├── slot_jam.csv                # 5 slot × 50 menit
│   └── hari.csv                    # Senin–Jumat
├── hasil/                          # CSV, Excel, dan grafik hasil pengujian
├── test_ag.py                      # Unit test operator dan validasi
├── main.py                         # Versi terminal tanpa UI
├── requirements.txt
├── Jalankan_Genetica.bat           # Peluncur 1 klik Windows
└── .streamlit/config.toml          # Tema aplikasi
```

## 5. Penjelasan ringkas algoritma

- **Kromosom:** 20 gen; setiap gen adalah `(indeks_hari, indeks_slot_mulai, indeks_ruang)`.
- **Durasi:** 2 SKS menempati 2 slot (100 menit); 3 SKS menempati 3 slot (150 menit), tanpa menyeberang hari.
- **Fitness:** `1 / (1 + total pelanggaran)`.
- **Hard constraints:** bentrok dosen, bentrok kelas mahasiswa, bentrok ruang, kapasitas ruangan. Indeks hari/slot/ruang invalid juga dihukum.
- **Seleksi:** roulette wheel dan tournament.
- **Crossover:** one-point dan uniform.
- **Mutasi:** perubahan acak komponen gen (hari/slot/ruang).
- **Elitisme:** kromosom terbaik dipertahankan ke generasi berikutnya.
- **Uji UTS:** 10 run berseed berbeda: lima memakai roulette + one-point, lima memakai tournament + uniform.

Sebuah jadwal dianggap valid **dalam model simulasi** ketika `fitness == 1` dan semua pelanggaran bernilai nol.

## 6. Cara mengedit data

Sumber yang digunakan AG adalah file **CSV** di folder `data/`, bukan XLSX mentah (XLSX asli disimpan sebagai arsip). Editor Excel dapat dipakai untuk melihat CSV, tetapi untuk menyimpan gunakan **CSV UTF-8**. Nama kolom harus tetap sesuai format. `ID_Dosen_Pengampu` dapat berisi lebih dari satu ID yang dipisah `;` jika memang suatu kuliah diampu beberapa dosen, contohnya `D01;D03`. Jika demikian, **keduanya** akan dipakai untuk validasi bentrok.

Untuk data UTS, program saat ini memvalidasi jumlah tepat **20 mata kuliah, 8 dosen, 5 ruang, 5 hari, dan 5 slot**. Jika ingin melakukan perubahan skala nantinya (UAS), perlu sesuaikan validasi `load_data()` di `src/genetic_timetable.py`.

## 7. Tes dan jalankan versi terminal

```powershell
.venv\Scripts\python.exe test_ag.py
.venv\Scripts\python.exe main.py
```

`main.py` melakukan 10 run default tanpa UI. `test_ag.py` memverifikasi operator, bentrok dosen, kapasitas, dll.

## 8. Cara upload ke GitHub

Di repository GitHub yang sudah kamu buat: **Add file → Upload files**. Upload isi folder proyek kecuali `.venv` dan `__pycache__`. Jika memakai Git:

```bash
git init
git add .
git commit -m "Initial commit: aplikasi UTS Genetica"
git branch -M main
git remote add origin https://github.com/USERNAME/UTS-Algoritma-Genetika-Penjadwalan-Kuliah.git
git push -u origin main
```

**Ganti `USERNAME` dan URL repository** dengan milikmu. Jika repository GitHub sudah memiliki commit README, lakukan clone terlebih dahulu agar riwayat tidak bertabrakan; atau unggah lewat halaman web.

Tambahkan dosen sebagai kolaborator sesuai ketentuan proyek, dan isi README dengan anggota/NIM/tautan repo sebelum pengumpulan.

## 9. Batasan yang harus disebut saat presentasi

1. Kapasitas lima ruangan belum terkonfirmasi dan dipilih untuk simulasi.
2. Sebagian kelas masih berupa ID simulasi, sehingga bentrok aktual mahasiswa antar-kelas tersebut belum dapat dipastikan.
3. Hasil 10 run berbeda dapat terjadi jika mengganti parameter dan random seed.
4. Solusi sudah dievaluasi terhadap empat hard constraint, tetapi **soft constraint** belum menjadi target UTS.



## Perbaikan bug Session State `xlsx_bytes`

Versi ini telah memperbaiki kasus `KeyError: st.session_state has no key 'xlsx_bytes'`.
Workbook kini disiapkan sebelum hasil optimasi disimpan ke session state,
variabel `xlsx_bytes` selalu diinisialisasi, dan file Excel dapat dibentuk kembali
saat navigasi/rerun jika `records` masih tersedia.

Jika mengganti file lama saja, salin `app.py` dari paket ini ke folder proyek lama,
timpa file `app.py`, kemudian hentikan server (`Ctrl+C`) dan jalankan ulang:

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```
