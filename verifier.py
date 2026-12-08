class CoherenceError(RuntimeError): pass

class Verifier:
    def __init__(self, caches, memory):
        self.caches, self.memory = caches, memory
        self.reference = {}

    def check(self, base, step, read=None):
        lines = [cache.lookup(base) for cache in self.caches]
        valid = [line for line in lines if line is not None]
        states = [line.state if line else 'I' for line in lines]
        expected = [self.reference.get(a,0) for a in range(base,base+self.memory.block,4)]
        def fail(rule):
            raise CoherenceError(f'Acceso {step}: {rule}; bloque 0x{base:X}; estados {states}')
        if any(s in ('M','E') for s in states) and len(valid) != 1: fail('un solo escritor')
        if states.count('O') > 1 or ('O' in states and any(s not in ('O','S','I') for s in states)): fail('un solo dueño')
        if any(line.data != expected for line in valid): fail('copias al día')
        if read is not None and read[1] != self.reference.get(read[0],0): fail('lectura correcta')
        if not any(s in ('M','O') for s in states) and self.memory.read_block(base) != expected: fail('memoria al día sin dueño')
