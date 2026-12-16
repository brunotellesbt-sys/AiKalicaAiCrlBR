"""Read Journey's linked map headers. The first covering connection wins, even on a reef."""
from collections import deque
from functools import lru_cache
from struct import unpack_from

RIVER = (0, 29, 0, 16)
SEA = (95, 67, 6, 17)
NORTH = (37, 8, 9, 18)
SOUTH = (0, 30, 5, 35)
ROUTES = {'cinnabar': ('U'*40 + 'R'*155 + 'U'*25 + 'RUR', NORTH),
          'rota115': ('D'*56 + 'R'*30 + 'D'*3, SOUTH)}
DIRECTION = {'D': (1, 0, 1), 'U': (2, 0, -1), 'L': (3, -1, 0), 'R': (4, 1, 0)}
REVERSE = dict(zip('DULR', 'UDRL'))


class Coast:
    def __init__(self, data):
        self.data = data

    def pointer(self, offset):
        value, = unpack_from('<I', self.data, offset)
        assert 0x08000000 <= value < 0x08000000 + len(self.data)
        return value - 0x08000000

    @lru_cache(maxsize=48)
    def layout(self, group, number):
        head = self.pointer(self.pointer(0x1516C90 + 4*group) + 4*number)
        layout = self.pointer(head)
        w, h = unpack_from('<II', self.data, layout)
        assert 0 < w <= 1024 and 0 < h <= 1024
        links = []
        if unpack_from('<I', self.data, head + 12)[0]:
            addr = self.pointer(head + 12)
            count, = unpack_from('<I', self.data, addr)
            assert count <= 128
            if count:
                start = self.pointer(addr + 4)
                links = [unpack_from('<IiBB', self.data, start + 12*i) for i in range(count)]
        return w, h, self.pointer(layout+12), links

    def word(self, pos):
        g, m, x, y = pos
        w, h, data, _ = self.layout(g, m)
        assert 0 <= x < w and 0 <= y < h
        return unpack_from('<H', self.data, data + 2*(y*w+x))[0]

    def adjacent(self, pos, key):
        g, m, x, y = pos
        direction, dx, dy = DIRECTION[key]
        w, h, _, links = self.layout(g, m)
        x, y = x+dx, y+dy
        if 0 <= x < w and 0 <= y < h:
            return g, m, x, y
        for side, offset, group, number in links:
            if side != direction:
                continue
            width, height, _, _ = self.layout(group, number)
            a, b = {'D': (x-offset, 0), 'U': (x-offset, height-1),
                    'L': (width-1, y-offset), 'R': (0, y-offset)}[key]
            if 0 <= a < width and 0 <= b < height:
                return group, number, a, b
        return None

    def step(self, pos, key):
        dest = self.adjacent(pos, key)
        assert dest and self.adjacent(dest, REVERSE[key]) == pos, (pos, key, dest)
        assert self.word(dest) & 0xFC00 == 0x1000, (dest, hex(self.word(dest)))
        return dest

    def gap(self):
        """Chain the south coast's actual offsets. No global origin is assumed."""
        assert self.adjacent(RIVER, 'L') is None
        assert self.word(RIVER) == 0x1189
        assert self.word(self.adjacent(SEA, 'R')) == 0x15F9
        pos = SEA
        dx = dy = 0
        for key in ROUTES['rota115'][0]:
            pos = self.step(pos, key)
            _, x, y = DIRECTION[key]
            dx, dy = dx+x, dy+y
        assert pos == SOUTH
        w = self.layout(*pos[:2])[0]
        edge = (*pos[:2], w-1, pos[3])
        east = self.adjacent(edge, 'R')
        assert east[:3] == RIVER[:3] and self.adjacent(east, 'L') == edge
        # Relative to Route114. This header alignment is not a playable river crossing.
        x, y = pos[2]-w-dx, east[3]-dy
        assert (x, y) == (-65, RIVER[3])
        return dict(sea_xy=[x, y], reef_x=x+1, missing_x=[x+2, -1], missing_columns=-x-2)


def routes(coast):
    """Plan from the west face only. All stored paths still need a real controller run."""
    start = coast.adjacent(RIVER, 'L')
    if start is None:
        raise ValueError('Rota 114 (0,16) sem conexão a oeste')
    if coast.step(RIVER, 'L')[:2] == RIVER[:2]:
        raise ValueError('A saída não chegou ao mapa vizinho')
    previous = {RIVER: None, start: (RIVER, 'L')}
    queue = deque([start])
    pending = {pos: name for name, (_, pos) in ROUTES.items()}
    result = {}
    while queue and pending:
        current = queue.popleft()
        if current in pending:
            keys, pos = [], current
            while pos != RIVER:
                pos, key = previous[pos]
                keys.append(key)
            result[pending.pop(current)] = ''.join(reversed(keys))
        for key in DIRECTION:
            dest = coast.adjacent(current, key)
            if not dest or dest in previous or dest[:2] == RIVER[:2]:
                continue
            if coast.word(dest) & 0xFC00 != 0x1000 or coast.adjacent(dest, REVERSE[key]) != current:
                continue
            if len(previous) >= 200000:
                raise ValueError('Busca excedeu 200 mil casas')
            previous[dest] = (current, key)
            queue.append(dest)
    if pending:
        raise ValueError('Sem percurso recíproco para ' + ', '.join(pending.values()))
    return result
