# Revisi dataset 58 mata kuliah

Dataset asli dipertahankan byte-per-byte; hanya loader disesuaikan. UTS `data/` tidak berubah. `app.py` memperbaiki ekspresi kondisional yang menampilkan DeltaGenerator. `test_uas.py` diperbarui untuk 58 sesi dan kasus kapasitas dinamis. Generator lama menulis ke `data_simulasi_60_arsip`, bukan `data_uas`.

Perubahan ruang lingkup: 58 mata kuliah unik, 20 dosen, 10 ruang, 7 ID kelas, 5 hari, 12 slot/hari (60 slot/minggu), 46 sesi 3 SKS dan 12 sesi 2 SKS. Preferensi mencakup 20 dosen dengan 600 pasangan dosen-hari-slot. Jumlah peserta 3–95. Tidak ada atribut semester eksplisit. Nama, penugasan, ID kelas dan status diambil dari CSV; 32 berstatus OBE_simulasi, 26 OBE_dan_referensi_genap. Kapasitas simulasi dan preferensi belum dikonfirmasi sebagai data administratif. Seluruh sesi dengan ID kelas sama dianggap konflik jika waktunya berimpit, termasuk mata kuliah agama. Jam 12.00–12.50 termasuk slot yang boleh dipakai karena dataset tidak memuat istirahat; tidak ada aturan jenis ruang.

## Reproduksi

```powershell
python -m pip install -r requirements.txt
python -m unittest test_uas -v
python main.py --screen-runs 5 --confirm-runs 30 --generations 10 --seed 101 --output hasil/eksperimen_uas_58
```

Seed screening 101–105; seed konfirmasi/pembanding 106–135. Uji OFAT 8 konfigurasi. Waktu komputasi berbeda pada perangkat lain. Jangan menggunakan data hasil 60 sesi untuk artikel terbaru. Grafik internal UTS dan UAS berbeda objektif; perbandingan skor akhir memakai objektif UAS yang sama.
