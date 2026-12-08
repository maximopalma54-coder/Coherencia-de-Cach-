from .mesi import MESI

class MOESI(MESI):
    name = 'MOESI'
    LOCAL = {**MESI.LOCAL, ('O','R'): (None,'O'),
             ('O','W'): ('BusUpgr','M')}
    SNOOP = {**MESI.SNOOP,
             ('M','BusRd'): ('O',True,False),
             ('M','BusRdX'): ('I',True,False),
             ('O','BusRd'): ('O',True,False),
             ('O','BusRdX'): ('I',True,False),
             ('O','BusUpgr'): ('I',False,False)}

    def on_eviction(self, state):
        return state in ('M','O')
