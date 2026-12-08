import random

def generate(path, procs, accesses, p_write, p_shared, seed, block=32):
    if not 0 <= p_write <= 1 or not 0 <= p_shared <= 1 or accesses < 1: raise ValueError('Parámetros de generación inválidos')
    rng = random.Random(seed)
    # Regiones alineadas y disjuntas incluso con bloques configurables.
    shared_base = ((0x1000+block-1)//block)*block
    stride = ((max(0x10000,1024+block)+block-1)//block)*block
    private_base = ((shared_base+256+stride-1)//stride)*stride
    with open(path,'w',encoding='utf-8') as f:
        f.write(f'# procs={procs} accesos={accesses} escrituras={p_write} compartidos={p_shared} semilla={seed}\n')
        for _ in range(accesses):
            p = rng.randrange(procs)
            shared = rng.random() < p_shared
            base = shared_base if shared else private_base + p*stride
            address = base+4*rng.randrange(64 if shared else 256)
            if rng.random() < p_write: f.write(f'P{p} W 0x{address:04X} {rng.randint(1,999)}\n')
            else: f.write(f'P{p} R 0x{address:04X}\n')
