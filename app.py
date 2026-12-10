"""GENETICA UAS — Streamlit; gunakan app_uts.py untuk dashboard arsip UTS."""
from pathlib import Path
import csv, io, statistics, json, zipfile
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.data_uas import load_dataset,load_zip,dataset_zip
from src.genetic_timetable import schedule_records
from src.genetic_uas import UASConfig,Objective,run_uas,run_baseline
from src.experiments_uas import experiment,row,summarize
from src.excel_export import create_xlsx

st.set_page_config(page_title='GENETICA • UAS',page_icon='🧬',layout='wide')
css=Path(__file__).parent/'assets'/'style.css'
st.markdown(f'<style>{css.read_text(encoding="utf-8")}</style>',unsafe_allow_html=True)

def csv_bytes(rows):
    return pd.DataFrame(rows).to_csv(index=False).encode('utf-8-sig')
def hero(title,desc):
    st.markdown(f'<div class="hero"><span class="eyebrow">GENETICA / UAS • TEKNIK INFORMATIKA</span><h1>{title}</h1><p>{desc}</p></div>',unsafe_allow_html=True)
def frame(rows): st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
def chart(history):
    fig=go.Figure()
    for k,name in [('fitness_terbaik','Terbaik'),('fitness_rata_populasi','Rata-rata populasi')]:
        fig.add_scatter(x=[r['generasi'] for r in history],y=[r[k] for r in history],name=name,mode='lines')
    fig.update_layout(xaxis_title='Generasi',yaxis_title='Fitness',template='plotly_dark',height=370)
    st.plotly_chart(fig,use_container_width=True)
def controls(key,experiment_mode=False):
    a,b,c=st.columns(3)
    with a:
        pop=100 if experiment_mode else st.selectbox('Populasi',[50,100,200],index=1,key=key+'p')
        generations=st.number_input('Maksimum generasi',1,2000,100,key=key+'g')
    with b:
        pc=.8 if experiment_mode else st.slider('Probabilitas crossover',0.,1.,.8,.01,key=key+'c')
        pm=.05 if experiment_mode else st.slider('Probabilitas mutasi awal per gen',0.,1.,.05,.01,key=key+'m')
        cross=st.selectbox('Crossover',['uniform','one_point'],key=key+'x')
    with c:
        sel='tournament' if experiment_mode else st.selectbox('Seleksi',['tournament','roulette'],key=key+'s')
        pref=st.number_input('Bobot preferensi dosen',1,100,1,key=key+'w1'); gap=st.number_input('Bobot jeda mahasiswa',1,100,1,key=key+'w2')
    return UASConfig(population_size=pop,max_generations=generations,crossover_rate=pc,mutation_rate=pm,selection=sel,crossover=cross,preference_weight=pref,gap_weight=gap)

with st.sidebar:
    st.markdown('<div class="brand-title">◈ GENE<span>TICA</span></div><div class="brand-sub">TIMETABLE OPTIMIZER / UAS</div>',unsafe_allow_html=True)
    page=st.radio('Menu',['Beranda','Dataset & Aturan','Optimasi AG','Jadwal Kuliah','Eksperimen & Pembanding','Panduan'])
    st.divider(); source=st.radio('Dataset aktif',['UAS final (58 matkul)','UTS asli (20 sesi)','Unggah ZIP CSV'])
    uploaded=st.file_uploader('Dataset ZIP',type='zip') if source=='Unggah ZIP CSV' else None
    if source=='Unggah ZIP CSV' and uploaded is None: st.info('Unggah ZIP berisi CSV sesuai template.'); st.stop()
    try:
        import hashlib
        if uploaded:
            blob=uploaded.getvalue(); data=load_zip(blob); identity=hashlib.sha256(blob).hexdigest()
        else:
            folder='data_uas' if source.startswith('UAS') else 'data'; blob=dataset_zip(Path(__file__).parent/folder); data=load_zip(blob); identity=hashlib.sha256(blob).hexdigest()
    except (ValueError,KeyError,OSError,UnicodeError,TypeError,zipfile.BadZipFile) as exc:
        st.error(f'Dataset tidak valid: {exc}'); st.stop()
    if st.session_state.get('identity')!=identity:
        for k in ['result','exp','runs']: st.session_state.pop(k,None)
        st.session_state['identity']=identity
    st.caption(f'{len(data.courses)} sesi • {len(data.teachers)} dosen • {len(data.rooms)} ruang')
    st.caption('Hasil berlaku untuk dataset aktif.')

if source!='Unggah ZIP CSV': st.warning('Dataset bawaan memuat asumsi simulasi atau referensi. Kapasitas ruang dan preferensi tidak diklaim sebagai data resmi.')
if not data.preferences: st.info('Tidak ada preferensi dosen pada dataset aktif; penalti preferensi menjadi nol.')

if page=='Beranda':
    hero('Optimasi jadwal kuliah','Algoritma Genetika UAS: fitness berbobot, mutasi adaptif, repair operator, dan eksperimen terkontrol.')
    for col,label,n in zip(st.columns(4),['Sesi kuliah','Dosen','Ruangan','Slot mingguan'],[len(data.courses),len(data.teachers),len(data.rooms),len(data.days)*len(data.slots)]): col.metric(label,n)
    st.markdown('### Alur aplikasi')
    st.markdown('1. Periksa atau unggah dataset.\n2. Jalankan optimasi otomatis atau manual.\n3. Validasi jadwal dan ekspor CSV/Excel.\n4. Jalankan eksperimen parameter dan bandingkan AG UAS dengan AG UTS.')
    st.markdown('### Fitness berbobot')
    st.latex(r'F=\frac{1}{1+w_H H+w_P P+w_J J}')
    st.write('H = total bentrok keras; P = slot mengajar di luar preferensi; J = slot kosong di antara perkuliahan pada hari yang sama. Bobot hard otomatis minimal melebihi batas atas seluruh penalti soft.')
    st.info('Jadwal valid jika H = 0, walaupun fitness kurang dari 1 karena soft constraint.')
elif page=='Dataset & Aturan':
    hero('Dataset dan aturan','Periksa masukan, gunakan data bawaan atau unggah ZIP berisi CSV skema UTS atau UAS final.')
    st.download_button('Unduh template data UAS (ZIP)',dataset_zip(),file_name='template_data_uas.zip')
    tabs=st.tabs(['Mata kuliah','Dosen','Ruang','Slot','Preferensi'])
    with tabs[0]: frame([dict(ID=c.id,Kode=c.kode,Nama=c.nama,Kelas=c.kelas,Semester=c.semester,SKS=c.sks,Peserta=c.mahasiswa,Dosen='; '.join(c.dosen),Status=c.status_kelas) for c in data.courses])
    with tabs[1]: frame([dict(ID=k,Nama=v) for k,v in data.teachers.items()])
    with tabs[2]: frame([r.__dict__ for r in data.rooms])
    with tabs[3]: st.write(', '.join(data.days)); frame(data.slots)
    with tabs[4]: frame([dict(Dosen=k,Hari=data.days[d],Slot=data.slots[s]['ID_Slot']) for k,p in data.preferences.items() for d,s in sorted(p)])
    st.markdown('**Hard:** bentrok dosen, kelas, ruangan, kapasitas, dan indeks tidak valid. **Soft:** preferensi dosen dan jeda mahasiswa per kelas per hari. Satu SKS = satu slot 50 menit berurutan. Dosen tanpa data preferensi bebas pada semua slot.')
elif page=='Optimasi AG':
    hero('Evolusi jadwal','Mode otomatis atau manual. Algoritma terus mencari solusi soft yang lebih baik setelah jadwal valid ditemukan.')
    mode=st.radio('Mode konfigurasi',['Otomatis','Manual'],horizontal=True)
    cfg=UASConfig() if mode=='Otomatis' else controls('opt')
    st.caption(f'Populasi {cfg.population_size} | Generasi {cfg.max_generations} | Pc {cfg.crossover_rate} | Pm {cfg.mutation_rate} | {cfg.selection} / {cfg.crossover}')
    method=st.radio('Metode',['AG UAS','AG UTS'],horizontal=True)
    seed=st.number_input('Seed awal',0,2**31-1,101,key='optseed'); count=st.selectbox('Jumlah run',[1,10,30])
    if st.button('Jalankan optimasi',type='primary'):
        progress=st.progress(0); obj=Objective(data,cfg); results=[]
        for i in range(count):
            result=(run_uas if method=='AG UAS' else run_baseline)(data,seed+i,cfg,obj); results.append(result); progress.progress((i+1)/count)
        best=min(results,key=lambda r:r['penalti']); st.session_state['result']=best; st.session_state['runs']=[row(r,cfg,'Optimasi','Optimasi') for r in results]
    result=st.session_state.get('result')
    if result:
        st.subheader('Hasil terakhir: '+result['method']); a,b,c,d=st.columns(4)
        a.metric('Fitness UAS',f'{result["fitness_terbaik"]:.6f}'); b.metric('Hard',sum(result['pelanggaran'].values())); c.metric('Soft (jumlah)',sum(result['soft'].values())); d.metric('Durasi run terbaik',f'{result["durasi_detik"]:.2f} s')
        if sum(result['pelanggaran'].values())==0: st.success('Jadwal valid terhadap hard constraint model.')
        else: st.error('Jadwal belum valid. Masih ada pelanggaran hard.')
        st.caption(f'Bobot hard efektif {result["hard_weight"]}; grafik AG UTS memakai fitness internal hard-only, berbeda dari skor akhir UAS.')
        chart(result['history']); frame(st.session_state.get('runs',[]))
        if st.session_state.get('runs'): st.download_button('Unduh hasil per run',csv_bytes(st.session_state['runs']),'hasil_run.csv')
elif page=='Jadwal Kuliah':
    hero('Jadwal terbaik','Tabel hari × slot dan detail hasil optimasi. Unduh jadwal untuk laporan.')
    r=st.session_state.get('result')
    if not r: st.info('Jalankan Optimasi AG atau Eksperimen terlebih dahulu.'); st.stop()
    records=schedule_records(r['jadwal'],*data.args(),data.teachers)
    total = sum(r['pelanggaran'].values())
    if total == 0:
        st.success('Valid: tidak ada bentrok keras.')
    else:
        st.error(f'Belum valid: {total} pelanggaran hard.')
    frame([dict(Kendala=k,Jumlah=v) for k,v in {**r['pelanggaran'],**r['soft']}.items()])
    filter_class=st.selectbox('Filter kelas',['Semua']+sorted({c.kelas for c in data.courses})); filter_room=st.selectbox('Filter ruang',['Semua']+[room.nama for room in data.rooms]); grid=[]
    for s,slot in enumerate(data.slots):
        line={'Slot':slot['Jam_Mulai']+'–'+slot['Jam_Selesai']}
        for i,day in enumerate(data.days):
            line[day]='\n'.join(f'{c.nama} ({c.kelas}) • {data.rooms[ri].nama}' for c,(di,start,ri) in zip(data.courses,r['jadwal']) if i==di and start<=s<start+c.sks and (filter_class=='Semua' or c.kelas==filter_class) and (filter_room=='Semua' or data.rooms[ri].nama==filter_room)) or '—'
        grid.append(line)
    frame(grid); st.subheader('Detail sesi (seluruh jadwal)'); frame(records)
    a,b=st.columns(2)
    a.download_button('Unduh CSV jadwal',csv_bytes(records),'jadwal_genetica.csv')
    b.download_button('Unduh Excel jadwal',create_xlsx({'Jadwal':records,'Hari_x_Slot':grid,'Validasi':[["Kendala","Jumlah"]]+[[k,v] for k,v in {**r['pelanggaran'],**r['soft']}.items()],'Konvergensi':r['history']}),'jadwal_genetica.xlsx')
elif page=='Eksperimen & Pembanding':
    hero('Eksperimen terkontrol','OFAT: ubah satu parameter pada satu waktu, pilih konfigurasi terbaik, uji ulang dengan seed baru, dan bandingkan dengan AG UTS.')
    st.write('Populasi 50/100/200; crossover 0,6/0,8/0,9; mutasi 0,01/0,05/0,1; seleksi roulette/tournament. Delapan konfigurasi unik.')
    cfg=controls('exp',True); a,b,c=st.columns(3)
    screen=a.number_input('Run per konfigurasi screening',1,100,5); confirm=b.number_input('Run konfirmasi & pembanding',1,100,30); seed=c.number_input('Seed awal',0,2**31-1,101,key='expseed')
    st.caption(f'Total {8*screen+2*confirm} run. Proses berjalan di sesi ini dan bisa memerlukan waktu sesuai ukuran data.')
    if confirm<30: st.warning('Mode pengujian singkat; belum memenuhi minimal 30 run konfigurasi terbaik.')
    if st.button('Mulai eksperimen',type='primary'):
        progress=st.progress(0); status=st.empty()
        def update(i,n,l,m): progress.progress(i/n); status.text(f'{i}/{n} — {l} — {m}')
        ex=experiment(data,cfg,screen,confirm,seed,update); st.session_state['exp']=ex; st.session_state['result']=ex['best']; st.session_state['runs']=[r for r in ex['rows'] if r['fase']=='Konfirmasi']
    ex=st.session_state.get('exp')
    if ex:
        st.success('Konfigurasi terpilih: '+ex['chosen_label']); st.json(ex['chosen_config']); st.caption(f"Konfirmasi: {ex['confirm_runs']} run/metode; screening: {ex['screen_runs']} run/konfigurasi")
        if ex['confirm_runs']<30: st.warning('Hasil ini bukan eksperimen akhir UAS (kurang dari 30 run).')
        frame(ex['summary']); s=pd.DataFrame([r for r in ex['summary'] if r['fase']!='Screening']).set_index('metode'); st.bar_chart(s[['mean_fitness']]); st.bar_chart(s[['mean_durasi_detik']]); st.write('Uji statistik opsional:',ex['statistical_test']); chart(ex['best']['history'])
        a,b,c=st.columns(3); a.download_button('CSV seluruh run',csv_bytes(ex['rows']),'hasil_eksperimen.csv'); b.download_button('CSV ringkasan',csv_bytes(ex['summary']),'ringkasan_eksperimen.csv'); c.download_button('Excel eksperimen',create_xlsx({'Ringkasan':ex['summary'],'Per_Run':ex['rows'],'Konvergensi':ex['histories'],'Konfigurasi':[['Parameter','Nilai']]+[[k,v] for k,v in ex['chosen_config'].items()]+[['screen_runs',ex['screen_runs']],['confirm_runs',ex['confirm_runs']],['dataset_sha256',identity]],'Uji_Statistik':[['Parameter','Nilai']]+[[k,v] for k,v in ex['statistical_test'].items()]}),'eksperimen_uas.xlsx')
        st.download_button('CSV konvergensi seluruh run konfirmasi',csv_bytes(ex['histories']),'konvergensi_semua.csv')
else:
    hero('Panduan GENETICA','Proyek UAS Algoritma Genetika')
    st.code('python -m pip install -r requirements.txt\npython -m streamlit run app.py',language='bash')
    st.markdown('**Eksperimen CLI:** `python main.py --screen-runs 5 --confirm-runs 30 --generations 10 --seed 101 --output hasil/eksperimen_uas_58`\n\n**Dashboard UTS arsip:** `python -m streamlit run app_uts.py`\n\n**Model:** satu gen menyimpan (hari, slot mulai, ruang), satu kromosom menyimpan semua sesi. Mutasi adaptif naik jika tidak ada perbaikan selama 5 generasi berturut-turut. Repair memindahkan gen yang konflik ke kandidat dengan bentrok lebih kecil. Elitisme mempertahankan solusi terbaik.\n\n**Pembanding:** AG UTS asli pada dataset dan parameter yang sama; berhenti saat hard = 0. Skor akhir keduanya dihitung dengan objektif UAS yang sama.\n\nLihat README untuk batasan data, metode eksperimen, dan checklist penyerahan.')
