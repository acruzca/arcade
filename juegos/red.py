import random
from collections import deque

import pygame as pg

from motor import *

DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def rotate(mask, n=1):
    for _ in range(n % 4):
        mask = ((mask << 1) | (mask >> 3)) & 15
    return mask


class Red(Game):
    title = "Red de energía"
    genre = "PUZLE LÓGICO"
    accent = (255, 216, 101)
    description = "Gira los conectores para alimentar los 36 nodos de una instalación."
    controls = (
        "Clic izquierdo: girar 90°   ·   Clic derecho: girar en sentido contrario"
    )
    goal = "Conecta todos los nodos a la central en menos de 180 segundos."

    def __init__(self):
        super().__init__()
        self.n = 6
        self.size = 76
        self.origin = V(292, 179)
        self.solution = [[0] * 6 for _ in range(6)]
        self.source = (0, 0)
        visited = {self.source}
        stack = [self.source]
        while stack:
            x, y = stack[-1]
            options = [
                (i, x + dx, y + dy)
                for i, (dx, dy) in enumerate(DIRS)
                if 0 <= x + dx < 6
                and 0 <= y + dy < 6
                and (x + dx, y + dy) not in visited
            ]
            if options:
                i, nx, ny = random.choice(options)
                self.solution[y][x] |= 1 << i
                self.solution[ny][nx] |= 1 << ((i + 2) % 4)
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()
        self.board = [
            [rotate(m, random.randrange(4)) for m in row] for row in self.solution
        ]
        self.moves = 0
        self.powered = self.flood()
        if len(self.powered) == 36:
            self.board[0][0] = rotate(self.board[0][0])
            self.powered = self.flood()

    def flood(self):
        seen = {self.source}
        q = deque([self.source])
        while q:
            x, y = q.popleft()
            for i, (dx, dy) in enumerate(DIRS):
                nx, ny = x + dx, y + dy
                if (
                    self.board[y][x] & (1 << i)
                    and 0 <= nx < 6
                    and 0 <= ny < 6
                    and self.board[ny][nx] & (1 << ((i + 2) % 4))
                    and (nx, ny) not in seen
                ):
                    seen.add((nx, ny))
                    q.append((nx, ny))
        return seen

    def event(self, e):
        if e.type == pg.MOUSEBUTTONDOWN and e.button in (1, 3):
            x = int((e.pos[0] - self.origin.x) // self.size)
            y = int((e.pos[1] - self.origin.y) // self.size)
            if 0 <= x < 6 and 0 <= y < 6:
                self.board[y][x] = rotate(self.board[y][x], 1 if e.button == 1 else 3)
                self.moves += 1
                self.powered = self.flood()
                self.score = len(self.powered) * 30
                tone(300 + len(self.powered) * 10, 0.04, 0.075)

    def step(self, dt, keys, mouse):
        if len(self.powered) == 36:
            self.score = (
                1080
                + max(0, 500 - self.moves * 3)
                + max(0, int(180 - self.elapsed) * 3)
            )
            self.end(True, "Todos los nodos están alimentados.")
        elif self.elapsed >= 180:
            self.end(False, "Se ha agotado la reserva de energía.")

    def scene(self, s):
        s.fill((26, 33, 45), AREA)
        for y in range(6):
            for x in range(6):
                p = self.origin + V(x * self.size, y * self.size)
                c = p + V(self.size / 2)
                r = pg.Rect(*p, self.size, self.size)
                enabled = (x, y) in self.powered
                col = self.accent if enabled else (102, 133, 158)
                rect(s, (68, 60, 44) if enabled else (37, 51, 68), r.inflate(-5, -5), 9)
                rect(s, (119, 102, 62) if enabled else BORDER, r.inflate(-5, -5), 9, 1)
                mask = self.board[y][x]
                for i, (dx, dy) in enumerate(DIRS):
                    if mask & (1 << i):
                        pg.draw.line(s, col, c, c + V(dx, dy) * (self.size / 2), 8)
                pg.draw.circle(s, col, c, 10)
                pg.draw.circle(s, (255, 248, 207) if enabled else (44, 58, 75), c, 4)
                if (x, y) == self.source:
                    diamond(s, (255, 255, 240), c, 18)
        txt(s, "NODOS", 18, (53, 218), MUTED, True)
        txt(s, f"{len(self.powered)}/36", 36, (53, 243), self.accent, True)
        bar(s, (53, 295), 182, len(self.powered) / 36, self.accent)
        txt(s, "GIROS", 18, (53, 341), MUTED, True)
        txt(s, self.moves, 32, (53, 366), INK, True)
        txt(s, "CENTRAL", 18, (792, 218), MUTED, True)
        diamond(s, self.accent, (809, 262), 15)
        txt(s, "Tiempo restante", 17, (792, 333), MUTED)
        txt(s, f"{max(0, 180 - int(self.elapsed))} s", 31, (792, 356), INK, True)
