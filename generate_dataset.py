"""Generator arsip simulasi 60 sesi. Output terpisah; tidak menimpa dataset final 58."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(name):
    with (ROOT/'data'/name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write(name,rows):
    with (ROOT/'data_simulasi_60_arsip'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def main():
    (ROOT/'data_simulasi_60_arsip').mkdir(exist_ok=True)
    courses=read('mata_kuliah.csv'); teachers=read('dosen.csv'); rooms=read('ruangan.csv'); days=read('hari.csv')
    names='Pemrograman Dasar|Matematika Diskrit|Logika Informatika|Pengantar Teknologi Informasi|Aljabar Linear|Struktur Data|Arsitektur Komputer|Jaringan Komputer|Basis Data I|Interaksi Manusia Komputer|Kecerdasan Buatan|Pengolahan Citra Digital|Sistem Informasi|Keamanan Jaringan|Pemrograman Berorientasi Objek|Analisis Algoritma|Pemrograman Mobile|Data Mining|Komputasi Awan Lanjut|Sistem Terdistribusi|Pembelajaran Mesin|Visualisasi Data|Komputasi Paralel|Audit Sistem Informasi|Pengujian Perangkat Lunak|Internet of Things|Sistem Pendukung Keputusan|Sistem Pakar|Pemodelan dan Simulasi|Teknologi Multimedia|Forensik Digital|Analisis Data|Pengembangan Game|Pemrograman API|Manajemen Basis Data|Rekayasa Kebutuhan|Kewirausahaan Teknologi|Big Data|Kriptografi|Metodologi Penelitian'.split('|')
    for i,name in enumerate(names):
        n=21+i; semester=['II','IV','VI','VIII'][i%4]; kelas=['A','B'][(i//4)%2]
        courses.append(dict(ID_MK=f'MK{n:02}',Kode_MK=f'SIM{n:03}',Nama_Mata_Kuliah=name,Kelas_Referensi=kelas,Prodi='S-1 TI',Semester=semester,SKS=2 if i%3==0 else 3,Jumlah_Mahasiswa=30+(i*7)%21,ID_Dosen_Pengampu=f'D{9+i%12:02}',Peran_Dosen='SIMULASI',ID_Kelas=f'TI-{semester}-{kelas}',Status_Kelas='SIMULASI_UAS'))
    for n in range(9,21): teachers.append(dict(ID_Dosen=f'D{n:02}',Nama_Dosen=f'Dosen Simulasi {n:02}'))
    for n in range(6,11): rooms.append(dict(ID_Ruang=f'R{n:02}',Nama_Ruangan=f'Ruang Simulasi {n:02}',Kapasitas_Simulasi=60 if n%2==0 else 80,Status_Kapasitas='SIMULASI_UAS'))
    def jam(m): return f'{m//60:02}.{m%60:02}'
    slots=[dict(ID_Slot=f'S{i+1:02}',Jam_Mulai=jam(420+50*i),Jam_Selesai=jam(470+50*i)) for i in range(8)]
    prefs=[dict(ID_Dosen=t['ID_Dosen'],ID_Hari=d['ID_Hari'],ID_Slot=s['ID_Slot']) for i,t in enumerate(teachers) for d in days for j,s in enumerate(slots) if (j<6 if i%2==0 else j>=2)]
    for name,rows in zip(['mata_kuliah.csv','dosen.csv','ruangan.csv','hari.csv','slot_jam.csv','preferensi_dosen.csv'],[courses,teachers,rooms,days,slots,prefs]): write(name,rows)
if __name__=='__main__': main()
