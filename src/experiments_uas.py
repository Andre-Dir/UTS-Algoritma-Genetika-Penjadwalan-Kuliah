"""OFAT screening, independent 30-seed confirmation, paired UTS comparison."""
from dataclasses import asdict, replace
from collections import defaultdict
import statistics as stats
from .genetic_uas import UASConfig,Objective,run_uas,run_baseline

def configurations(base):
    base=replace(base,population_size=100,crossover_rate=.8,mutation_rate=.05,selection='tournament')
    yield 'Referensi',base
    for field,values in [('population_size',[50,200]),('crossover_rate',[.6,.9]),('mutation_rate',[.01,.1]),('selection',['roulette'])]:
        for v in values: yield f'{field}={v}',replace(base,**{field:v})

def row(result,config,label,phase):
    return dict(fase=phase,konfigurasi=label,metode=result['method'],seed=result['seed'],populasi=config.population_size,generasi_maks=config.max_generations,pc=config.crossover_rate,pm=config.mutation_rate,seleksi=config.selection,crossover=config.crossover,elitisme=config.elitism,adaptif=config.adaptive if result['method']=='AG UAS' else False,repair=config.repair if result['method']=='AG UAS' else False,bobot_hard=result['hard_weight'],bobot_preferensi=config.preference_weight,bobot_jeda=config.gap_weight,fitness=result['fitness_terbaik'],penalti=result['penalti'],hard=sum(result['pelanggaran'].values()),**result['pelanggaran'],**result['soft'],generasi_valid=result['generasi_valid_pertama'],generasi_akhir=result['generasi_berjalan'],evaluasi=result['evals'],durasi_detik=result['durasi_detik'])

def summarize(rows):
    grouped=defaultdict(list)
    for r in rows: grouped[r['fase'],r['konfigurasi'],r['metode']].append(r)
    output=[]
    for (phase,label,method),rs in grouped.items():
        out=dict(fase=phase,konfigurasi=label,metode=method,n=len(rs),valid=sum(r['hard']==0 for r in rs),valid_persen=100*sum(r['hard']==0 for r in rs)/len(rs))
        for key in ['fitness','penalti','hard','preferensi_dosen','jeda_mahasiswa','durasi_detik','evaluasi']:
            vals=[r[key] for r in rs]; out['mean_'+key]=stats.mean(vals); out['sd_'+key]=stats.stdev(vals) if len(vals)>1 else None
        output.append(out)
    return output

def experiment(data,base=UASConfig(),screen_runs=5,confirm_runs=30,seed=101,callback=None):
    if screen_runs<1 or confirm_runs<1: raise ValueError('Jumlah run harus positif')
    configs=dict(configurations(base)); obj=Objective(data,base); rows=[]; histories=[]; best_result=None
    total=len(configs)*screen_runs+2*confirm_runs; done=0
    def execute(cfg,label,phase,s,method):
        nonlocal done,best_result
        result=(run_uas if method=='AG UAS' else run_baseline)(data,s,cfg,obj)
        rows.append(row(result,cfg,label,phase)); done+=1
        if phase=='Konfirmasi' and method=='AG UAS' and (best_result is None or result['penalti']<best_result['penalti']): best_result=result
        if phase!='Screening':
            for h in result['history']:
                histories.append(dict(fase=phase,konfigurasi=label,metode=method,seed=s,generasi=h['generasi'],fitness_internal_terbaik=h['fitness_terbaik'],fitness_internal_rata=h['fitness_rata_populasi'],penalti_UAS=h.get('penalti_terbaik'),hard=h.get('hard'),soft=h.get('soft'),mutasi=h.get('mutasi')))
        if callback: callback(done,total,label,method)
    for label,cfg in configs.items():
        for s in range(seed,seed+screen_runs): execute(cfg,label,'Screening',s,'AG UAS')
    # Select by feasibility, then mean weighted penalty, then deterministic label.
    rank=sorted(summarize(rows),key=lambda x:(-x['valid_persen'],x['mean_penalti'],x['konfigurasi']))
    label=rank[0]['konfigurasi']; chosen=configs[label]
    for s in range(seed+screen_runs,seed+screen_runs+confirm_runs):
        execute(chosen,label,'Konfirmasi',s,'AG UAS'); execute(chosen,label,'Pembanding',s,'AG UTS')
    paired=[(a['penalti'],b['penalti']) for a,b in zip([r for r in rows if r['fase']=='Konfirmasi'],[r for r in rows if r['fase']=='Pembanding'])]
    stats_result=dict(n=len(paired),metode='Wilcoxon signed-rank, dua sisi, penalti UAS berpasangan',p_value=None,statistic=None,catatan='Opsional: scipy diperlukan')
    try:
        from scipy.stats import wilcoxon
        if all(a==b for a,b in paired): stats_result.update(p_value=1.,statistic=0.,catatan='Semua selisih nol; p=1 sebagai konvensi, tanpa menjalankan uji.')
        else:
            w=wilcoxon([a for a,b in paired],[b for a,b in paired]); stats_result.update(p_value=float(w.pvalue),statistic=float(w.statistic),catatan='Interpretasi eksploratif; uji paired, seed konfirmasi terpisah dari screening.')
    except ImportError: pass
    return dict(rows=rows,summary=summarize(rows),histories=histories,chosen_label=label,chosen_config=asdict(chosen),best=best_result,statistical_test=stats_result,screen_runs=screen_runs,confirm_runs=confirm_runs)
