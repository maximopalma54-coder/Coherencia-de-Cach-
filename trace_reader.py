from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Access:
    processor_id: int
    operation: str
    address: int
    value: int | None = None

def read_trace(path, procs):
    with open(path, encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            try:
                fields = line.split()
                if len(fields) < 3: raise ValueError('faltan campos')
                p, op, addr = fields[:3]
                if not re.fullmatch(r'P\d+', p) or not 0 <= int(p[1:]) < procs: raise ValueError('procesador inexistente')
                if op not in ('R', 'W'): raise ValueError('operación desconocida')
                if len(fields) != (4 if op == 'W' else 3): raise ValueError('cantidad incorrecta de campos o escritura sin valor')
                if not re.fullmatch(r'0[xX][0-9a-fA-F]+', addr): raise ValueError('dirección hexadecimal inválida')
                address = int(addr, 16)
                if address % 4: raise ValueError('dirección no alineada')
                yield Access(int(p[1:]), op, address, int(fields[3]) if op == 'W' else None)
            except ValueError as e:
                raise ValueError(f'Línea {number}: {e}') from e
