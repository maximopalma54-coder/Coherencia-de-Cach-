from dataclasses import dataclass, field

@dataclass
class Line:
    state: str = 'I'
    tag: int = -1
    data: list = field(default_factory=list)

class Cache:
    def __init__(self, config):
        self.block = config.block
        self.sets = config.cache // config.block
        self.lines = [Line() for _ in range(self.sets)]

    def decode_address(self, address):
        number, offset = divmod(address, self.block)
        tag, index = divmod(number, self.sets)
        return index, tag, offset // 4, number * self.block

    def lookup(self, address):
        index, tag, _, _ = self.decode_address(address)
        line = self.lines[index]
        return line if line.tag == tag and line.state != 'I' else None

    def base(self, index, line):
        return (line.tag * self.sets + index) * self.block

    def install_block(self, address, state, data):
        index, tag, _, _ = self.decode_address(address)
        line = Line(state, tag, list(data))
        self.lines[index] = line
        return line
