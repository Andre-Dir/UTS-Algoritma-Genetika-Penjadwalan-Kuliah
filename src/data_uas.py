"""Dataset UAS: format CSV lama, ditambah preferensi slot dosen."""
from dataclasses import dataclass
from pathlib import Path
import csv, io, zipfile
from .genetic_timetable import Course, Room, ROOT

FILES = ('mata_kuliah.csv','dosen.csv','ruangan.csv','hari.csv','slot_jam.csv','preferensi_dosen.csv')
@dataclass
class Dataset:
    courses: list
    rooms: list
    days: list
    slots: list
    teachers: dict
    preferences: dict  # ID dosen -> set (indeks hari, indeks slot) yang disukai
    def args(self):
        return self.courses,self.rooms,self.days,self.slots

def parse_dataset(raw):
    def read(name, required):
        if name not in raw: raise ValueError(f'File wajib tidak tersedia: {name}')
        reader=csv.DictReader(io.StringIO(raw[name].decode('utf-8-sig')))
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f'{name}: kolom wajib {required}')
        rows=list(reader)
        if not rows and name!='preferensi_dosen.csv': raise ValueError(f'{name} kosong')
        return rows
    def unique(rows,key):
        ids=[r[key].strip() for r in rows]
        if any(not x for x in ids) or len(ids)!=len(set(ids)): raise ValueError(f'{key} kosong atau duplikat')
    # Dukungan skema UTS lama dan dataset UAS final 58 matkul (tanpa mengubah CSV).
    cr=read(FILES[0],['ID_MK','Kode_MK','ID_Kelas','SKS','Status_Kelas'])
    aliases={'Nama_Mata_Kuliah':'Nama','Jumlah_Mahasiswa':'peserta','ID_Dosen_Pengampu':'ID_Dosen'}
    for r in cr:
        for canonical, alias in aliases.items():
            if canonical not in r and alias not in r:
                raise ValueError(f'{FILES[0]}: kolom {canonical} atau {alias} wajib tersedia')
            if canonical not in r:
                r[canonical]=r[alias]
        r.setdefault('Semester','Tidak tersedia')
    tr=read(FILES[1],['ID_Dosen','Nama_Dosen']); rr=read(FILES[2],['ID_Ruang','Nama_Ruangan','Kapasitas_Simulasi'])
    dr=read(FILES[3],['ID_Hari','Nama_Hari']); sr=read(FILES[4],['ID_Slot','Jam_Mulai','Jam_Selesai'])
    for rows,key in [(cr,'ID_MK'),(tr,'ID_Dosen'),(rr,'ID_Ruang'),(dr,'ID_Hari'),(dr,'Nama_Hari'),(sr,'ID_Slot')]: unique(rows,key)
    teachers={r['ID_Dosen']:r['Nama_Dosen'] for r in tr}; days=[r['Nama_Hari'] for r in dr]
    rooms=[Room(r['ID_Ruang'],r['Nama_Ruangan'],int(r['Kapasitas_Simulasi'])) for r in rr]
    courses=[Course(r['ID_MK'],r['Kode_MK'],r['Nama_Mata_Kuliah'],r['ID_Kelas'],r['Semester'],int(r['SKS']),int(r['Jumlah_Mahasiswa']),tuple(dict.fromkeys(x.strip() for x in r['ID_Dosen_Pengampu'].split(';') if x.strip())),r['Status_Kelas']) for r in cr]
    if any(r.kapasitas<=0 for r in rooms): raise ValueError('Kapasitas harus positif')
    def minute(s):
        h,m=map(int,s.replace(':','.').split('.'))
        if not (0<=h<24 and 0<=m<60): raise ValueError('Format jam tidak valid')
        return h*60+m
    for i,s in enumerate(sr):
        if minute(s['Jam_Selesai'])-minute(s['Jam_Mulai'])!=50 or (i and minute(sr[i-1]['Jam_Selesai'])!=minute(s['Jam_Mulai'])): raise ValueError('Slot harus 50 menit, berurutan dan tanpa jeda (model SKS)')
    for c in courses:
        if not c.kelas.strip() or not c.dosen or any(t not in teachers for t in c.dosen) or not 1<=c.sks<=len(sr) or c.mahasiswa<=0 or not any(r.kapasitas>=c.mahasiswa for r in rooms): raise ValueError(f'Sesi tidak valid atau kapasitas tidak cukup: {c.id}')
    pref={}
    if FILES[5] in raw:
        di={r['ID_Hari']:i for i,r in enumerate(dr)}; si={r['ID_Slot']:i for i,r in enumerate(sr)}
        for r in read(FILES[5],['ID_Dosen','ID_Hari','ID_Slot']):
            if r['ID_Dosen'] not in teachers or r['ID_Hari'] not in di or r['ID_Slot'] not in si: raise ValueError('Referensi preferensi tidak valid')
            pref.setdefault(r['ID_Dosen'],set()).add((di[r['ID_Hari']],si[r['ID_Slot']]))
    return Dataset(courses,rooms,days,sr,teachers,pref)

def load_dataset(folder=ROOT/'data_uas'):
    folder=Path(folder)
    return parse_dataset({name:(folder/name).read_bytes() for name in FILES if (folder/name).exists()})

def load_zip(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        raw={}
        for entry in z.infolist():
            name=Path(entry.filename).name
            if name in FILES:
                if name in raw or entry.file_size>5_000_000: raise ValueError('CSV ganda atau terlalu besar')
                raw[name]=z.read(entry)
    return parse_dataset(raw)

def dataset_zip(folder=ROOT/'data_uas'):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for n in FILES:
            if (Path(folder)/n).exists(): z.write(Path(folder)/n,n)
    return out.getvalue()
