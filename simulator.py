from cache import Cache
from memory import Memory
from bus import Bus
from metrics import Metrics
from verifier import Verifier
from protocols.msi import MSI

class Simulator:
    def __init__(self, config, protocol=None):
        self.config = config
        self.protocol = protocol or MSI()
        self.caches = [Cache(config) for _ in range(config.procs)]
        self.memory = Memory(config.block)
        self.metrics = Metrics(config.procs, config.block)
        self.bus = Bus(self.caches, self.memory, self.protocol, self.metrics)
        self.verifier = Verifier(self.caches, self.memory)

    def states(self, base):
        return [line.state if (line := cache.lookup(base)) else 'I' for cache in self.caches]

    def access(self, access, verbose=False):
        p, op, address, value = access.processor_id, access.operation, access.address, access.value
        cache = self.caches[p]
        index, _, word, base = cache.decode_address(address)
        before = self.states(base) if verbose else None
        counters = self.metrics.count.copy() if verbose else None
        line = cache.lookup(address)
        hit = line is not None
        self.metrics.access(p, hit, op)
        step = self.metrics.count['accesos']
        message, new_state = self.protocol.on_processor_access(line.state if hit else 'I', op)
        evicted = None
        if not hit:
            old = cache.lines[index]
            if old.state != 'I':
                evicted = cache.base(index, old)
                if self.protocol.on_eviction(old.state): self.bus.writeback(evicted, old.data)
                old.state = 'I'
        source = f'P{p} (local)'
        if message:
            data, provider, shared = self.bus.request(p, message, base)
            if not hit:
                new_state = self.protocol.resolve_fill(new_state, shared)
                line = cache.install_block(address, new_state, data)
                source = provider
        line.state = new_state
        fetched = line.data[word]
        if op == 'W':
            line.data[word] = value
            self.verifier.reference[address] = value
        if evicted is not None: self.verifier.check(evicted, step)
        self.verifier.check(base, step, (address,fetched) if op == 'R' else None)
        if verbose:
            print(f'[{step}] P{p} {op} 0x{address:04X}'+(f' = {value}' if op=='W' else '')+f' | {"ACIERTO" if hit else "FALLO"} | bus: {message or "—"}')
            print('  '+ '  '.join(f'P{i}: {a}→{b}' if a!=b else f'P{i}: {a}' for i,(a,b) in enumerate(zip(before,self.states(base)))))
            print(f'  dato desde {source}: {fetched}'+(f'; nuevo valor: {value}' if op=='W' else ''))
            changes = [f'{k}: +{self.metrics.count[k]-counters[k]}' for k in ('intervenciones','invalidaciones','act_memoria','writebacks') if self.metrics.count[k]!=counters[k]]
            if evicted is not None: changes.append(f'desalojo 0x{evicted:04X}')
            if changes: print('  '+ '; '.join(changes))
        return fetched if op == 'R' else None

    def run(self, accesses, verbose=False):
        for a in accesses: self.access(a, verbose)
        return self.metrics.summary()
