"""Uji unit/regresi tanpa Streamlit. Jalankan python -m unittest test_uas -v."""
import random, unittest
from dataclasses import replace
from src.data_uas import Dataset,load_dataset,load_zip,dataset_zip
from src.genetic_timetable import Course,Room,count_violations
from src.genetic_uas import UASConfig,Objective,run_uas,run_baseline
from src.experiments_uas import configurations,summarize,row

class TestUAS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_dataset(); cls.cfg=UASConfig(population_size=20,max_generations=5); cls.obj=Objective(cls.data,cls.cfg)
    def test_dataset(self):
        d=self.data; self.assertEqual((len(d.courses),len(d.teachers),len(d.rooms)),(58,20,10)); self.assertEqual(load_zip(dataset_zip()),d)
    def test_hard_matches_uts(self):
        rng=random.Random(5)
        for _ in range(5):
            genes=[rng.choice(x) for x in self.obj.options]
            self.assertEqual(self.obj.evaluate(genes)[1],count_violations(genes,*self.data.args()))
        i=next(i for i,c in enumerate(self.data.courses) if any(r.kapasitas<c.mahasiswa for r in self.data.rooms))
        genes[i]=(0,0,next(j for j,r in enumerate(self.data.rooms) if r.kapasitas<self.data.courses[i].mahasiswa))
        self.assertEqual(self.obj.evaluate(genes)[1],count_violations(genes,*self.data.args()))
        self.assertGreater(self.obj.evaluate(genes[:-1])[1]['indeks'],0)
    def test_soft_and_weight(self):
        c=Course('1','A','A','K','I',1,10,('D',),'TEST'); d=Dataset([c,replace(c,id='2')],[Room('R','R',30)],['Senin'],[{}, {}, {}],{'D':'D'},{'D':{(0,0)}})
        o=Objective(d,UASConfig(hard_weight=1,preference_weight=2,gap_weight=3)); cost,h,s=o.evaluate([(0,0,0),(0,2,0)])
        self.assertEqual(sum(h.values()),0); self.assertEqual(s,{'preferensi_dosen':1,'jeda_mahasiswa':1}); self.assertEqual(cost,5); self.assertGreater(o.hard_weight,5)
        self.assertGreater(o.evaluate([(0,0,0),(0,0,0)])[0],cost)
    def test_repair(self):
        rng=random.Random(2); a=[rng.choice(opts) for opts in self.obj.options]; b=self.obj.repair(a,rng)
        self.assertLessEqual(sum(self.obj.evaluate(b)[1].values()),sum(self.obj.evaluate(a)[1].values()))
        self.assertEqual(len(b),len(self.data.courses)); self.assertTrue(all(g in opts for g,opts in zip(b,self.obj.options)))
    def test_run_and_reproducibility(self):
        a=run_uas(self.data,101,self.cfg,self.obj); b=run_uas(self.data,101,self.cfg,self.obj)
        self.assertEqual(a['jadwal'],b['jadwal']); self.assertEqual(a['history'],b['history']); self.assertEqual(a['penalti'],self.obj.evaluate(a['jadwal'])[0]); self.assertEqual(a['fitness_terbaik'],1/(1+a['penalti']))
        self.assertTrue(all(x['penalti_terbaik']>=y['penalti_terbaik'] for x,y in zip(a['history'],a['history'][1:])))
        self.assertEqual(sum(a['pelanggaran'].values()),0)
    def test_baseline_same_objective(self):
        b=run_baseline(self.data,102,self.cfg,self.obj); self.assertEqual(b['penalti'],self.obj.evaluate(b['jadwal'])[0]); self.assertEqual(b['fitness_terbaik'],1/(1+b['penalti']))
    def test_configs_and_summary(self):
        cs=list(configurations(self.cfg)); self.assertEqual(len(cs),8)
        self.assertEqual({c.population_size for _,c in cs},{50,100,200}); self.assertEqual({c.mutation_rate for _,c in cs},{.01,.05,.1}); self.assertEqual({c.crossover_rate for _,c in cs},{.6,.8,.9}); self.assertEqual({c.selection for _,c in cs},{'roulette','tournament'})
        r=run_uas(self.data,101,self.cfg,self.obj); a=row(r,self.cfg,'test','test'); s=summarize([a,dict(a,fitness=.5)]); self.assertEqual(s[0]['n'],2); self.assertIsNotNone(s[0]['sd_fitness'])
if __name__=='__main__': unittest.main()
