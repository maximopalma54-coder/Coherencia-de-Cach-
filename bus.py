class Bus:
    def __init__(self, caches, memory, protocol, metrics):
        self.caches, self.memory, self.protocol, self.metrics = caches, memory, protocol, metrics
        self.skip_invalidation = False  # únicamente para prueba negativa

    def request(self, sender, message, base):
        c = self.metrics.count
        c[message.lower()] += 1
        data, source, shared = None, None, False
        for p, cache in enumerate(self.caches):
            if p == sender: continue
            line = cache.lookup(base)
            if line is None: continue
            shared = True
            new, supplies, updates = self.protocol.on_bus_event(line.state, message)
            if supplies:
                if data is not None: raise RuntimeError('Más de una fuente de datos')
                data, source = list(line.data), f'P{p}'
                c['intervenciones'] += 1
            if updates:
                self.memory.write_block(base, line.data)
                c['act_memoria'] += 1
            if new == 'I' and not (self.skip_invalidation and message == 'BusRdX'):
                c['invalidaciones'] += 1
                line.state = 'I'
            elif new != 'I': line.state = new
        if message != 'BusUpgr' and data is None:
            data, source = self.memory.read_block(base), 'memoria'
        return data, source, shared

    def writeback(self, base, data):
        self.memory.write_block(base, data)
        self.metrics.count['writebacks'] += 1
