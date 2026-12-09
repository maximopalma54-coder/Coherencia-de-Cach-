import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from config import Config
from simulator import Simulator
from trace_reader import read_trace
from verifier import CoherenceError
from trace_generator import generate

ROOT=Path(__file__).resolve().parents[1]
class TestMSI(unittest.TestCase):
    def test_reference(self):
        keys='aciertos fallos busrd busrdx busupgr intervenciones invalidaciones act_memoria writebacks trafico_bytes'.split()
        expected={'T1':(2,6,4,2,1,3,4,3,0,220),'T2':(3,1,1,0,1,0,0,0,0,40),'T3a':(0,8,0,8,0,7,7,7,0,288),'T3b':(6,2,0,2,0,0,0,0,0,72),'T4':(1,6,5,1,1,1,0,1,1,256)}
        for name,values in expected.items():
            with self.subTest(trace=name):
                result=Simulator(Config()).run(read_trace(ROOT/'traces'/f'{name}.txt',3))
                self.assertEqual(tuple(result[k] for k in keys),values)
    def test_addresses(self):
        cache=Simulator(Config()).caches[0]
        for addr,expected in [(0x40,(2,0,0,0x40)),(0x44,(2,0,1,0x40)),(0x104,(8,0,1,0x100)),(0x120,(9,0,0,0x120)),(0x440,(2,1,0,0x440))]:
            self.assertEqual(cache.decode_address(addr),expected)
    def test_bad_traces(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.txt'
            for line in ['P0 W 0x40','P0 X 0x40','P3 R 0x40','P0 R 0x41']:
                with self.subTest(line=line):
                    path.write_text('# comment\n'+line+'\n')
                    with self.assertRaisesRegex(ValueError,'Línea 2'):
                        list(read_trace(path,3))
    def test_injected_error(self):
        sim=Simulator(Config()); sim.bus.skip_invalidation=True
        with self.assertRaisesRegex(CoherenceError,'Acceso 5: un solo escritor'):
            sim.run(read_trace(ROOT/'traces/T1.txt',3))
    def test_traffic(self):
        sim=Simulator(Config()); sim.metrics.count.update(busrd=4,busrdx=2,busupgr=1,writebacks=0)
        self.assertEqual(sim.metrics.summary()['trafico_bytes'],220)
    def test_seed(self):
        with TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'a',Path(tmp)/'b'
            for p in (a,b): generate(p,4,100,.3,.2,42)
            self.assertEqual(a.read_bytes(),b.read_bytes())
if __name__=='__main__': unittest.main()
