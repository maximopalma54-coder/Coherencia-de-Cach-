from .msi import MSI

class MESI(MSI):
    name = 'MESI'
    LOCAL = {**MSI.LOCAL, ('I','R'): ('BusRd','E'),
             ('E','R'): (None,'E'), ('E','W'): (None,'M')}
    SNOOP = {**MSI.SNOOP, ('E','BusRd'): ('S',False,False),
             ('E','BusRdX'): ('I',False,False)}

    def resolve_fill(self, state, shared):
        return 'S' if state == 'E' and shared else state
