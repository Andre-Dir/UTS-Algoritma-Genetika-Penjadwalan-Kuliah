# Pembaruan GENETICA — Dua Mode Konfigurasi

## Yang berubah

Menu **Optimasi AG** kini menyediakan dua pilihan:

- **⚡ Otomatis (Default):** langsung menggunakan populasi 100, maksimal 350 generasi, probabilitas crossover 85%, mutasi per gen 9%, elitisme 2, dan seed 101. Tidak perlu mengubah slider. Untuk **10 run UTS**, percobaan 1–5 memakai roulette + one-point dan 6–10 memakai tournament + uniform. Untuk **1 run**, menggunakan tournament + uniform.
- **🛠️ Manual (Advanced):** dapat mengatur populasi, generasi, crossover, mutasi, elitisme, seed, seleksi dan metode crossover sendiri.

Kedua mode menyediakan pilihan **1 run coba cepat** dan **10 run UTS**. Pergantian mode mengubah tampilan konfigurasi, tidak langsung menjalankan optimasi. Jalankan melalui tombol **Jalankan Optimasi Sekarang**.

File Excel hasil unduhan memuat mode dan parameter yang digunakan pada sheet **Ringkasan**.

## Cara pemasangan

### Cara 1 — Paket lengkap (disarankan)

1. Tutup aplikasi Streamlit di terminal VS Code (`Ctrl+C`).
2. Ekstrak ZIP paket lengkap dan buka folder `UTS_AG_TI_VSCode` di VS Code.
3. Jalankan dengan environment Python sebelumnya (jika membuat folder baru, install requirements bila belum):

   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   .venv\Scripts\python.exe -m streamlit run app.py
   ```

4. Buka `http://localhost:8501`, lalu menu **Optimasi AG**.

### Cara 2 — Paket patch (jika ingin mempertahankan folder proyek lama)

1. Ekstrak ZIP patch ke dalam folder `UTS_AG_TI_VSCode` yang sudah ada.
2. **Timpa ketiga file** pada lokasi yang sesuai: `app.py`, `assets/style.css`, dan **tambahkan** `src/config_modes.py`.
3. Jalankan kembali aplikasi dengan perintah Streamlit yang biasa digunakan.

Penting: **jangan hanya menimpa `app.py`**, karena versi dua mode juga memerlukan modul baru `src/config_modes.py`.

## Tes mandiri

```powershell
.venv\Scripts\python.exe test_ag.py
.venv\Scripts\python.exe test_config_modes.py
```

Jika ingin cepat melihat tampilan, pilih **Otomatis** + **1 run • coba cepat**. Jika perlu memenuhi pengujian UTS, jalankan **10 run • UTS**.

> Dataset masih memuat beberapa asumsi simulasi (kapasitas ruang dan sebagian kelas). Jadwal valid berarti valid terhadap model simulasi, bukan data penjadwalan resmi universitas.
