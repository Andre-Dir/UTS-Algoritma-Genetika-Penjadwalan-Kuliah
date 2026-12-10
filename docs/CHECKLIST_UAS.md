# Pemetaan ketentuan PDF UAS → implementasi

| Ketentuan (hal. 2–3) | Implementasi | Status |
|---|---|---|
| Skala sekitar 60 mata kuliah, 20 dosen, 10 ruang | `data_uas/` | Tersedia; tambahan simulasi, verifikasi data resmi diperlukan |
| Fitness berbobot dan soft constraint | `Objective.evaluate` | Tersedia, diuji |
| Minimal dua perbaikan operator | Mutasi adaptif + repair | Tersedia, diuji mesin |
| Eksperimen populasi/Pc/Pm/seleksi | `src/experiments_uas.py` | Tersedia, smoke test berhasil |
| Minimal 30 run konfigurasi terbaik | Default konfirmasi 30 seed/metode | Skrip tersedia, eksperimen penuh belum dijalankan |
| Pembanding, mean, SD, waktu | AG UTS asli, skor akhir bersama | Tersedia, smoke test berhasil |
| Statistik opsional | Wilcoxon berpasangan | Tersedia; perlu data eksperimen akhir |
| UI unggah, parameter, grafik, unduh | `app.py` | Kode tersedia; browser belum diuji |
| Kode, data, skrip reproduktif | Paket ini | Tersedia |
| Laporan, video, presentasi, peer assessment, repositori | Tugas kelompok lanjutan | Belum dibuat/dikirim |
