import unittest
from pathlib import Path
from config import Config
from simulator import Simulator
from protocols import PROTOCOLS
from trace_reader import read_trace
from verifier import CoherenceError

ROOT = Path(__file__).resolve().parents[1]
KEYS = 'aciertos fallos busrd busrdx busupgr intervenciones invalidaciones act_memoria writebacks trafico_bytes'.split()
EXPECTED = {
 'MSI': [(2,6,4,2,1,3,4,3,0,220),(3,1,1,0,1,0,0,0,0,40),(0,8,0,8,0,7,7,7,0,288),(6,2,0,2,0,0,0,0,0,72),(1,6,5,1,1,1,0,1,1,256)],
 'MESI': [(2,6,4,2,1,3,4,3,0,220),(3,1,1,0,0,0,0,0,0,36),(0,8,0,8,0,7,7,7,0,288),(6,2,0,2,0,0,0,0,0,72),(1,6,5,1,0,1,0,1,1,252)],
 'MOESI': [(2,6,4,2,1,4,4,0,0,220),(3,1,1,0,0,0,0,0,0,36),(0,8,0,8,0,7,7,0,0,288),(6,2,0,2,0,0,0,0,0,72),(1,6,5,1,0,1,0,0,2,288)]}
TRACES = ['T1','T2','T3a','T3b','T4']

class TestAllProtocols(unittest.TestCase):
    def test_reference_all(self):
        for name, cls in PROTOCOLS.items():
            for trace, expected in zip(TRACES, EXPECTED[name]):
                with self.subTest(protocol=name, trace=trace):
                    sim = Simulator(Config(), cls())
                    result = sim.run(read_trace(ROOT/'traces'/f'{trace}.txt',3))
                    self.assertEqual(tuple(result[k] for k in KEYS), expected)

    def test_states_t1(self):
        for name, cls in PROTOCOLS.items():
            with self.subTest(protocol=name):
                sim = Simulator(Config(), cls())
                steps = list(read_trace(ROOT/'traces/T1.txt',3))
                expected = [('S' if name=='MSI' else 'E','I','I'),('S','S','I'),('M','I','I'),('O' if name=='MOESI' else 'S','I','S'),('I','M','I'),('I','M','I'),('I','I','M'),('S','I','O' if name=='MOESI' else 'S')]
                for step, states in zip(steps, expected):
                    sim.access(step)
                    self.assertEqual(tuple(sim.states(0x40)), states)

    def test_negative_all(self):
        for name, cls in PROTOCOLS.items():
            with self.subTest(protocol=name):
                sim=Simulator(Config(),cls()); sim.bus.skip_invalidation=True
                with self.assertRaisesRegex(CoherenceError,'Acceso 5: un solo escritor'):
                    sim.run(read_trace(ROOT/'traces/T1.txt',3))

    def test_owned_upgrade(self):
        from trace_reader import Access
        for writer in (0,1):
            with self.subTest(writer=writer):
                sim=Simulator(Config(),PROTOCOLS['MOESI']())
                sim.access(Access(0,'W',0x40,10))
                sim.access(Access(1,'R',0x40,None))
                self.assertEqual(sim.states(0x40),['O','S','I'])
                self.assertEqual(sim.memory.read_block(0x40)[0],0)
                sim.access(Access(writer,'W',0x40,20))
                self.assertEqual(sim.states(0x40),['M','I','I'] if writer==0 else ['I','M','I'])
                self.assertEqual(sim.access(Access(2,'R',0x40,None)),20)
                self.assertEqual(sim.metrics.count['act_memoria'],0)
