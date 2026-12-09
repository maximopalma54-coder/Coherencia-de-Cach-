from .base import BaseProtocol

class MSI(BaseProtocol):
    name = 'MSI'
    # (mensaje, nuevo estado)
    LOCAL = {('I','R'): ('BusRd','S'), ('I','W'): ('BusRdX','M'),
             ('S','R'): (None,'S'), ('S','W'): ('BusUpgr','M'),
             ('M','R'): (None,'M'), ('M','W'): (None,'M')}
    # (nuevo estado, entrega datos, actualiza memoria)
    SNOOP = {('S','BusRd'): ('S',False,False),
             ('S','BusRdX'): ('I',False,False),
             ('S','BusUpgr'): ('I',False,False),
             ('M','BusRd'): ('S',True,True),
             ('M','BusRdX'): ('I',True,True)}

    def on_processor_access(self, state, operation):
        return self.LOCAL[state, operation]

    def on_bus_event(self, state, message):
        if state == 'I': return 'I', False, False
        if (state, message) not in self.SNOOP:
            raise RuntimeError(f'Evento incompatible: {state}, {message}')
        return self.SNOOP[state, message]

    def on_eviction(self, state):
        return state == 'M'
