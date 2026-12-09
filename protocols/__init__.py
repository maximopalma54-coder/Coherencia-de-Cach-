from .msi import MSI
from .mesi import MESI
from .moesi import MOESI

PROTOCOLS = {cls.name: cls for cls in (MSI, MESI, MOESI)}
