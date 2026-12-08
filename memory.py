class Memory:
    def __init__(self, block):
        self.block = block
        self.words = {}

    def read_block(self, base):
        return [self.words.get(a, 0) for a in range(base, base + self.block, 4)]

    def write_block(self, base, data):
        for i, value in enumerate(data):
            self.words[base + 4*i] = value
