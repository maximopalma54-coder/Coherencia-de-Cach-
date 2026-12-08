from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    procs: int = 3
    cache: int = 1024
    block: int = 32

    def __post_init__(self):
        if not 2 <= self.procs <= 16:
            raise ValueError('Se requieren entre 2 y 16 procesadores')
        if self.block < 4 or self.block % 4 or self.cache < self.block or self.cache % self.block:
            raise ValueError('Bloque múltiplo de 4 y caché múltiplo del bloque requeridos')
