"""AG UAS: fitness berbobot, mutasi adaptif dan repair konflik. Tanpa library AG."""
from dataclasses import dataclass
from collections import defaultdict, Counter
import random, statistics, time
from .genetic_timetable import (GAConfig, run_ga, roulette_selection, tournament_selection,
    one_point_crossover, uniform_crossover, count_violations)

@dataclass(frozen=True)
class UASConfig:
    population_size:int=100
    max_generations:int=100
    crossover_rate:float=.8
    mutation_rate:float=.05
    selection:str='tournament'
    crossover:str='uniform'
    elitism:int=2
    tournament_size:int=3
    preference_weight:int=1
    gap_weight:int=1
    hard_weight:int=10000
    adaptive:bool=True
    repair:bool=True

def validate_config(c):
    if not (2<=c.population_size and 1<=c.elitism<c.population_size and c.max_generations>=1 and c.tournament_size>=1 and 0<=c.mutation_rate<=1 and 0<=c.crossover_rate<=1 and c.selection in ('roulette','tournament') and c.crossover in ('uniform','one_point') and min(c.preference_weight,c.gap_weight,c.hard_weight)>0): raise ValueError('Konfigurasi AG tidak valid')

class Objective:
    def __init__(self,data,config):
        self.data=data; self.config=config
        # Batas atas soft: semua slot dosen tidak disukai + seluruh slot kelas menjadi jeda.
        upper=sum(c.sks*len(c.dosen) for c in data.courses)*config.preference_weight + len({c.kelas for c in data.courses})*len(data.days)*len(data.slots)*config.gap_weight
        self.hard_weight=max(config.hard_weight,upper+1)
        self.options=[]; self.pref=[]; self.keys=[]
        for c in data.courses:
            genes=[(d,s,r) for d in range(len(data.days)) for s in range(len(data.slots)-c.sks+1) for r,room in enumerate(data.rooms) if room.kapasitas>=c.mahasiswa]
            self.options.append(genes)
            self.pref.append({g:sum((g[0],sl) not in data.preferences[t] for t in c.dosen if t in data.preferences for sl in range(g[1],g[1]+c.sks)) for g in genes})
            self.keys.append({g:tuple((kind,entity,g[0],sl) for sl in range(g[1],g[1]+c.sks) for kind,entity in [('kelas',c.kelas),('ruangan',g[2])]+[('dosen',t) for t in c.dosen]) for g in genes})
    def evaluate(self,chrom):
        v={'dosen':0,'kelas':0,'ruangan':0,'kapasitas':0,'indeks':abs(len(chrom)-len(self.data.courses))}; seen=Counter(); masks=defaultdict(int); p=0
        for i,(g,c) in enumerate(zip(chrom,self.data.courses)):
            if g not in self.keys[i]:
                d,s,r=g
                if not (0<=d<len(self.data.days) and 0<=s<=len(self.data.slots)-c.sks and 0<=r<len(self.data.rooms)): v['indeks']+=1; continue
                v['kapasitas']+=1
                keys=tuple((kind,entity,d,sl) for sl in range(s,s+c.sks) for kind,entity in [('kelas',c.kelas),('ruangan',r)]+[('dosen',t) for t in c.dosen])
                p+=sum((d,sl) not in self.data.preferences[t] for t in c.dosen if t in self.data.preferences for sl in range(s,s+c.sks))
            else: keys=self.keys[i][g]; p+=self.pref[i][g]
            for k in keys: v[k[0]]+=seen[k]; seen[k]+=1
            masks[c.kelas,g[0]] |= ((1<<c.sks)-1)<<g[1]
        gap=sum(m.bit_length()-((m & -m).bit_length()-1)-m.bit_count() for m in masks.values())
        soft={'preferensi_dosen':p,'jeda_mahasiswa':gap}
        cost=self.hard_weight*sum(v.values())+self.config.preference_weight*p+self.config.gap_weight*gap
        return cost,v,soft
    def repair(self,chrom,rng):
        # Lepaskan gen bentrok dari occupancy, coba kandidat dengan konflik lebih kecil.
        out=chrom[:]; occ=Counter(k for i,g in enumerate(out) for k in self.keys[i][g]); order=list(range(len(out))); rng.shuffle(order)
        for i in order:
            g=out[i]; keys=self.keys[i][g]; old=sum(occ[k]-1 for k in keys)
            if old==0: continue
            for k in keys: occ[k]-=1
            best=g; rank=(old,self.pref[i][g]); opts=self.options[i]
            for cand in rng.sample(opts,min(24,len(opts))):
                score=(sum(occ[k] for k in self.keys[i][cand]),self.pref[i][cand])
                if score<rank: best,rank=cand,score
                if rank==(0,0): break
            out[i]=best
            for k in self.keys[i][best]: occ[k]+=1
        return out

def run_uas(data,seed,config=UASConfig(),objective=None):
    validate_config(config); obj=objective or Objective(data,config); rng=random.Random(seed); t0=time.perf_counter()
    population=[[rng.choice(opts) for opts in obj.options] for _ in range(config.population_size)]
    best=None; best_cost=float('inf'); stale=0; first=None; history=[]; evals=0
    for gen in range(config.max_generations+1):
        vals=[obj.evaluate(ch) for ch in population]; evals+=len(vals); costs=[x[0] for x in vals]; scores=[1/(1+c) for c in costs]
        idx=min(range(len(costs)),key=costs.__getitem__)
        if costs[idx]<best_cost: best=population[idx][:]; best_cost,v,soft=vals[idx]; stale=0
        else: stale+=1
        if first is None and sum(v.values())==0: first=gen
        rate=min(1.,config.mutation_rate*(1+min(stale//5,3))) if config.adaptive else config.mutation_rate
        history.append(dict(generasi=gen,fitness_terbaik=1/(1+best_cost),fitness_rata_populasi=statistics.mean(scores),penalti_terbaik=best_cost,hard=sum(v.values()),soft= sum(soft.values()),mutasi=rate))
        if best_cost==0 or gen==config.max_generations: break
        order=sorted(range(len(costs)),key=costs.__getitem__)
        new=[population[i][:] for i in order[:config.elitism]]
        def pick(): return roulette_selection(population,scores,rng) if config.selection=='roulette' else tournament_selection(population,scores,rng,config.tournament_size)
        cross=uniform_crossover if config.crossover=='uniform' else one_point_crossover
        while len(new)<config.population_size:
            a,b=pick(),pick(); children=cross(a,b,rng) if rng.random()<config.crossover_rate else (a[:],b[:])
            for child in children:
                if len(new)>=config.population_size: break
                for i,opts in enumerate(obj.options):
                    if rng.random()<rate: child[i]=rng.choice(opts)
                if config.repair: child=obj.repair(child,rng)
                new.append(child)
        population=new
    return dict(seed=seed,method='AG UAS',selection=config.selection,crossover=config.crossover,fitness_terbaik=1/(1+best_cost),penalti=best_cost,pelanggaran=v,soft=soft,hard_weight=obj.hard_weight,generasi_valid_pertama=first,generasi_berjalan=gen,durasi_detik=time.perf_counter()-t0,evals=evals,jadwal=best,history=history)

def run_baseline(data,seed,config=UASConfig(),objective=None):
    """AG asli UTS: hard-only, berhenti saat valid. Dinilai ulang dengan fitness UAS."""
    validate_config(config); obj=objective or Objective(data,config); t0=time.perf_counter()
    cfg=GAConfig(config.population_size,config.max_generations,config.crossover_rate,config.mutation_rate,config.elitism,config.tournament_size)
    r=run_ga(*data.args(),seed,cfg,config.selection,config.crossover)
    cost,v,soft=obj.evaluate(r['jadwal'])
    r.update(method='AG UTS',fitness_uts=r['fitness_terbaik'],fitness_terbaik=1/(1+cost),penalti=cost,pelanggaran=v,soft=soft,hard_weight=obj.hard_weight,evals=(r['generasi_berjalan']+1)*config.population_size,durasi_detik=time.perf_counter()-t0)
    # History asli adalah hard-only; jangan ditampilkan seolah fitness UAS.
    return r
