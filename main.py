"""CLI reproducible experiments. python main.py --help"""
import argparse,json,hashlib
from pathlib import Path
from src.data_uas import load_dataset,FILES
from src.genetic_uas import UASConfig
from src.experiments_uas import experiment
from src.genetic_timetable import write_csv,schedule_records,write_chart
from src.excel_export import create_xlsx

def main():
    p=argparse.ArgumentParser(description='GENETICA UAS: eksperimen OFAT + AG UTS pembanding')
    p.add_argument('--data',default='data_uas'); p.add_argument('--output',default='hasil/eksperimen_uas'); p.add_argument('--screen-runs',type=int,default=5); p.add_argument('--confirm-runs',type=int,default=30); p.add_argument('--generations',type=int,default=100); p.add_argument('--seed',type=int,default=101); p.add_argument('--quick',action='store_true',help='Smoke test saja, tidak memenuhi 30 run')
    args=p.parse_args()
    if args.quick: args.screen_runs,args.confirm_runs,args.generations=1,2,3
    d=load_dataset(args.data); cfg=UASConfig(max_generations=args.generations)
    result=experiment(d,cfg,args.screen_runs,args.confirm_runs,args.seed,lambda i,n,l,m:print(f'[{i}/{n}] {l}: {m}',flush=True))
    path=Path(args.output); path.mkdir(parents=True,exist_ok=True); best=result['best']; records=schedule_records(best['jadwal'],*d.args(),d.teachers)
    for name,rows in [('hasil_per_run',result['rows']),('ringkasan',result['summary']),('konvergensi_semua',result['histories']),('jadwal_terbaik',records),('konvergensi_terbaik',best['history'])]: write_csv(path/(name+'.csv'),rows)
    write_chart(best,path/'grafik_konvergensi.png')
    meta={k:v for k,v in result.items() if k not in ('rows','summary','histories','best')}; meta.update(seed_awal=args.seed,seed_jadwal_terbaik=best['seed'],penalti_jadwal_terbaik=best['penalti'],sha256_data={n:hashlib.sha256((Path(args.data)/n).read_bytes()).hexdigest() for n in FILES if (Path(args.data)/n).exists()},data=str(args.data),jumlah_sesi=len(d.courses),jumlah_dosen=len(d.teachers),jumlah_ruang=len(d.rooms),memenuhi_30_run=args.confirm_runs>=30,catatan='Data bawaan sebagian simulasi; bandingkan skor akhir memakai objektif UAS yang sama.')
    (path/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    (path/'Hasil_Eksperimen_UAS.xlsx').write_bytes(create_xlsx({'Ringkasan':result['summary'],'Per_Run':result['rows'],'Jadwal':records,'Konvergensi':best['history'],'Metadata':[[k,str(v)] for k,v in meta.items()]}))
    print('Konfigurasi terpilih:',result['chosen_label'],'| hasil:',path)
if __name__=='__main__': main()
