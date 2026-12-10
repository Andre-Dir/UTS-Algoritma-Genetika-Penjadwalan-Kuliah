# GENETICA — Optimasi Penjadwalan Kuliah | UAS

Pengembangan GENETICA UTS menjadi aplikasi UAS berbasis Streamlit dan Algoritma Genetika (AG) yang diimplementasikan sendiri. Tidak menggunakan DEAP, PyGAD, maupun library AG siap pakai. Mesin UTS dan dashboard awal tetap tersedia sebagai arsip dan pembanding.

## 1. Menjalankan di Windows / VS Code

Ekstrak ZIP, buka folder `GENETICA_UAS_VSCode` di VS Code, lalu buka terminal. Python 3.10+ diperlukan. Untuk Windows, jalankan:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Alternatif: klik dua kali `Jalankan_Genetica.bat`. Instalasi pertama memerlukan internet. Buka alamat lokal yang ditampilkan terminal (biasanya http://localhost:8501). `Ctrl+C` menghentikan server. Untuk Linux/macOS, buat venv dengan `python3 -m venv .venv`, lalu gunakan `.venv/bin/python` sebagai pengganti `.venv\Scripts\python.exe`.

Dashboard UTS lama: `python -m streamlit run app_uts.py` (gunakan interpreter venv jika belum diaktifkan).

## 2. Menu aplikasi

- **Beranda**: statistik dataset dan formula fitness.
- **Dataset & Aturan**: tabel sesi, dosen, ruang, slot, preferensi, serta template ZIP.
- **Optimasi AG**: mode Otomatis (100 populasi, 100 generasi, Pc 0,8, Pm 0,05, tournament/uniform) atau Manual; 1/10/30 run; pilih AG UAS atau AG UTS; grafik fitness dan validasi.
- **Jadwal Kuliah**: matriks hari × slot, filter kelas/ruang, detail semua sesi, CSV dan Excel. Semua sesi diunduh, meski tampilan difilter.
- **Eksperimen & Pembanding**: screening OFAT, konfirmasi 30 seed, statistik deskriptif, Wilcoxon opsional, grafik, ekspor.
- **Panduan**: cara menjalankan, model, dan operator.

## 3. Dataset dan batasan

`data/` adalah 20 sesi, 8 dosen, 5 ruang dan 5 slot per hari dari proyek awal. Berkas Excel asli dipertahankan. Kapasitas dan beberapa kelompok kelas asli sudah berupa asumsi simulasi.

`data_uas/` berisi keenam CSV asli dari `Dataset_GENETICA_UAS_58_Matkul(1).zip` (tanpa mengubah satu byte pun). Terdapat 58 mata kuliah unik/sesi, 20 dosen, 10 ruang, 7 kelompok kelas (TI-01–TI-07), 5 hari × 12 slot 50 menit (07.00–17.00), dan 600 entri preferensi. Terdapat 46 sesi 3 SKS dan 12 sesi 2 SKS (162 SKS-slot); 32 baris berstatus `OBE_simulasi`, 26 `OBE_dan_referensi_genap`. Dataset ditetapkan sebagai masukan final kelompok, bukan bukti bahwa seluruh data telah diverifikasi secara administratif. Kapasitas diberi nama `Kapasitas_Simulasi`; preferensi diperlakukan sebagai kendala lunak. Kolom semester tidak tersedia, sehingga aplikasi menampilkan `Tidak tersedia`, tanpa menebak dari ID kelas. Loader mendukung `Nama`/`Nama_Mata_Kuliah`, `peserta`/`Jumlah_Mahasiswa`, `ID_Dosen`/`ID_Dosen_Pengampu`. Satu baris = satu sesi. ID kelas dipertahankan apa adanya; jika kelas paralel atau kelompok agama sebenarnya berbeda, model tidak otomatis memisahkannya. Tidak ada jam istirahat, batasan khusus lab atau kalender libur pada model ini. Generator simulasi lama hanya arsip, tidak boleh menimpa data final.

Untuk mengganti dengan jadwal prodi, unduh template ZIP dari aplikasi, edit enam CSV lalu ZIP kembali dan unggah melalui sidebar. Atau edit `data_uas/` langsung. Lima file wajib: `mata_kuliah.csv`, `dosen.csv`, `ruangan.csv`, `hari.csv`, `slot_jam.csv`. File opsional `preferensi_dosen.csv` berisi `ID_Dosen,ID_Hari,ID_Slot`; setiap baris berarti slot yang disukai. Dosen tanpa baris preferensi dianggap tidak memiliki preferensi. Gunakan UTF-8, ID unik, jumlah mahasiswa dan kapasitas positif, serta pemisah `;` untuk tim dosen. Slot harus berurutan 50 menit tanpa jeda, dan SKS tidak boleh melampaui slot per hari. Kolom asli dan contoh tersedia pada template.

## 4. Model dan algoritma UAS

Kromosom adalah daftar gen dengan urutan sesi yang tetap. Gen `(hari, slot_mulai, ruang)` memakai indeks integer mulai 0. Sesi berdurasi SKS × 50 menit; gen diinisialisasi dari ruang dengan kapasitas cukup dan slot mulai yang tidak melewati hari. Setiap dosen dalam satu tim pengampu diperiksa secara terpisah.

### Fitness berbobot

```
H = bentrok_dosen + bentrok_kelas + bentrok_ruangan + kapasitas + indeks
P = jumlah slot dosen di luar preferensi (per dosen per slot)
J = jumlah slot kosong di antara kelas pertama dan terakhir untuk tiap kelompok kelas/hari
penalti = wH*H + wP*P + wJ*J
fitness = 1 / (1 + penalti)
```

Bentrok dihitung per pasangan sesi untuk setiap slot yang tumpang tindih. Pelanggaran kapasitas dihitung per sesi. Bobot default `wH=10000`, `wP=1`, `wJ=1`. Bobot hard efektif otomatis dinaikkan jika tidak lebih besar daripada batas atas penalti soft: `sum(SKS × jumlah dosen) × wP + jumlah kelas × jumlah hari × jumlah slot × wJ`. Dengan demikian, mengurangi satu pelanggaran hard lebih penting daripada seluruh perbaikan soft yang mungkin. `H=0` berarti valid terhadap model; fitness tidak harus 1. Fitness 1 berarti semua penalti nol. Aplikasi tidak menjanjikan setiap dataset memiliki solusi valid.

### Operator (dari nol)

1. Inisialisasi acak dari pilihan gen yang diperbolehkan.
2. Seleksi roulette wheel atau tournament (3 kandidat default).
3. One-point atau uniform crossover.
4. **Mutasi adaptif**: peluang mutasi per gen adalah `min(1, Pm_awal × (1 + min(stagnasi // 5, 3)))`. Naik setiap 5 generasi tanpa perbaikan, maksimal empat kali peluang awal (dibatasi 1); kembali ke awal ketika skor terbaik membaik. Gen yang bermutasi dipilih ulang dari ruang/waktu yang diperbolehkan.
5. **Repair operator**: hitung occupancy dosen, kelas, ruang; acak urutan gen; lepaskan gen yang bentrok dari occupancy; periksa hingga 24 pilihan posisi acak; pilih posisi dengan konflik lebih kecil, atau jika konflik sama pilih yang preferensinya lebih baik. Jangan memperburuk konflik hard. Tidak menjamin seluruh konflik langsung selesai.
6. Elitisme mempertahankan 2 individu terbaik. Evolusi berhenti bila penalti nol atau batas generasi tercapai; tidak berhenti hanya karena `H=0`.

## 5. Eksperimen terkontrol dan pembanding

Jalankan di terminal dari akar proyek setelah memasang requirements:

```bash
python main.py --screen-runs 5 --confirm-runs 30 --generations 10 --seed 101 --output hasil/eksperimen_uas_58
```

Untuk screening lebih kuat, gunakan `--screen-runs 30`. Opsi `--data`, `--output`, `--seed` dapat diubah; `python main.py --help` menampilkan seluruh opsi. Default menghasilkan 100 run (8 × 5 + 2 × 30). Proses dapat cukup berat; UI dan CLI menampilkan progres. Jangan jalankan bersamaan jika ingin mengukur waktu yang lebih stabil.

Metode OFAT (one factor at a time) menguji 8 konfigurasi unik: referensi 100/0,8/0,05/tournament; ubah hanya populasi (50/200), Pc (0,6/0,9), Pm (0,01/0,1), atau seleksi roulette. Crossover, bobot, dan batas generasi tetap. Setiap konfigurasi memakai seed screening sama. Pilih berdasarkan persentase valid tertinggi, lalu penalti rata-rata terendah, lalu label secara deterministik jika seri. Seed konfirmasi berbeda dari screening dan dipasangkan antara AG UAS dan AG UTS. Default screening seed 101–105, konfirmasi 106–135. Ini bukan pencarian semua kombinasi parameter (interaksi belum diuji).

Pembanding menjalankan fungsi AG UTS asli (hard-only, mutasi acak, tanpa repair dan adaptasi, berhenti saat valid), dengan data dan parameter konfigurasi terpilih yang sama. Jadwal akhir dinilai ulang memakai objektif UAS yang sama. Riwayat internal UTS bukan fitness berbobot dan tidak boleh ditumpuk sebagai grafik fitness UAS. Batas generasi/populasi sama; jumlah evaluasi dan waktu aktual dilaporkan karena kondisi berhenti serta biaya operator berbeda. Waktu tidak mencakup pemuatan/prekomputasi dataset bersama. Statistik: mean dan simpangan baku sampel (n−1), tingkat valid, jumlah evaluasi, waktu, penalti hard/soft; opsional Wilcoxon signed-rank dua sisi atas penalti berpasangan. Jangan menyimpulkan signifikansi dari smoke test.

Hasil eksperimen dataset 58 disimpan di `hasil/eksperimen_uas_58/`. Perintah di atas memakai batas 10 generasi untuk konsistensi pengujian dengan laporan sebelumnya; preset aplikasi tetap 100. Untuk percobaan 100 generasi, gunakan `--generations 100` dan folder output berbeda. Jangan mencampur hasil kedua batas generasi. Semua hasil 60 sesi sebelumnya bukan hasil dataset 58 dan tidak digunakan. `python main.py --quick --output hasil/temp_smoke_58` hanya untuk uji cepat.

## 6. Uji program

```bash
python test_ag.py
python test_config_modes.py
python -m unittest test_uas -v
```

Uji UAS mencakup skala data, unggah ZIP, konsistensi pelanggaran hard dengan mesin asli, soft constraint dan bobot, repair, reproduksibilitas seed, pembanding dan skenario eksperimen. Uji CLI, kompatibilitas data UTS dan ZIP asli, serta pengujian sintaks dilakukan. Streamlit tidak tersedia di lingkungan pengujian paket ini sehingga UI baru diuji melalui kompilasi Python, belum melalui browser. Jalankan aplikasi di VS Code setelah instalasi dependensi.

## 7. Struktur proyek

```
app.py                     dashboard UAS
app_uts.py                 dashboard UTS asli
main.py                    CLI eksperimen UAS
generate_dataset.py        generator simulasi lama (output terpisah)
src/genetic_uas.py         objective, mutasi adaptif, repair, AG UAS
src/genetic_timetable.py   mesin asli UTS dan fungsi ekspor
src/data_uas.py            loader dan validasi dataset
src/experiments_uas.py     OFAT, konfirmasi, pembanding, statistik
src/excel_export.py        ekspor Excel
data/                      data sumber UTS
data_uas/                  dataset final kelompok 58 sesi
hasil/eksperimen_uas_58/   hasil aktual dataset 58
hasil_uts_arsip/           keluaran lama (bukan hasil UAS)
docs/                      dokumentasi dan checklist
```

## 8. Checklist penyerahan

Kode, dataset final kelompok, skrip eksperimen, UI dan panduan tersedia. Kelompok perlu memverifikasi asumsi data prodi, memperbarui laporan ilmiah 15–25 halaman (minimal 10 referensi), membuat presentasi 20 menit, video demo 5–7 menit, lembar peer assessment, dan mengunggah repositori GitHub/GitLab serta mengundang dosen `noverara@gmail.com` sebagai kolaborator. File ZIP ini belum mengunggah repo atau mengundang dosen.
