import random

import pygame as pg

from motor import *


class Laberinto(Game):
    title = "Laberinto lumínico"
    genre = "EXPLORACIÓN / PUZLE"
    accent = (112, 232, 174)
    description = (
        "Encuentra tres señales y abre la salida de un laberinto nuevo en cada partida."
    )
    controls = "WASD / flechas: desplazarse por el laberinto"
    goal = "Recoge las tres señales y alcanza la salida antes de 150 segundos."

    def __init__(self):
        super().__init__()
        self.cols = 23
        self.rows = 13
        self.size = 35
        self.origin = V(118, 187)
        self.maze = [[1] * self.cols for _ in range(self.rows)]
        self.maze[1][1] = 0
        stack = [(1, 1)]
        while stack:
            x, y = stack[-1]
            candidates = [
                (x + dx, y + dy)
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                if 0 < x + dx < self.cols - 1
                and 0 < y + dy < self.rows - 1
                and self.maze[y + dy][x + dx]
            ]
            if candidates:
                nx, ny = random.choice(candidates)
                self.maze[(y + ny) // 2][(x + nx) // 2] = 0
                self.maze[ny][nx] = 0
                stack.append((nx, ny))
            else:
                stack.pop()
        self.player = (1, 1)
        self.exit = (self.cols - 2, self.rows - 2)
        candidates = [
            (x, y)
            for y in range(1, self.rows - 1, 2)
            for x in range(1, self.cols - 1, 2)
            if (x, y) not in (self.player, self.exit)
        ]
        self.signals = set(random.sample(candidates, 3))
        self.visited = {self.player}
        self.cool = 0
        self.moves = 0

    def center(self, k):
        return self.origin + V((k[0] + 0.5) * self.size, (k[1] + 0.5) * self.size)

    def move(self, dx, dy):
        x, y = self.player
        nx, ny = x + dx, y + dy
        if self.maze[ny][nx] == 0:
            self.player = (nx, ny)
            self.visited.add(self.player)
            self.moves += 1
            if self.player in self.signals:
                self.signals.remove(self.player)
                self.score += 300
                self.fx.burst(self.center(self.player), self.accent)
                tone(660, 0.10, 0.12)
            if self.player == self.exit and not self.signals:
                self.score += max(0, int(150 - self.elapsed) * 3)
                self.end(True, "Has encontrado la salida.")

    def step(self, dt, keys, mouse):
        self.cool -= dt
        if self.cool <= 0:
            for codes, d in (
                ((pg.K_a, pg.K_LEFT), (-1, 0)),
                ((pg.K_d, pg.K_RIGHT), (1, 0)),
                ((pg.K_w, pg.K_UP), (0, -1)),
                ((pg.K_s, pg.K_DOWN), (0, 1)),
            ):
                if any(keys[k] for k in codes):
                    self.move(*d)
                    self.cool = 0.095
                    break
        if self.elapsed >= 150:
            self.end(False, "Las señales se han apagado.")

    def scene(self, s):
        s.fill((16, 38, 40), AREA)
        for y in range(self.rows):
            for x in range(self.cols):
                p = self.origin + V(x * self.size, y * self.size)
                r = pg.Rect(p.x, p.y, self.size, self.size)
                if self.maze[y][x]:
                    rect(s, (41, 81, 79), r.inflate(-2, -2), 5)
                else:
                    rect(s, (21, 48, 48), r)
                    if (x, y) in self.visited:
                        pg.draw.circle(s, (73, 143, 125), r.center, 2)
        for k in self.signals:
            p = self.center(k)
            glow(s, self.accent, p, 7)
            diamond(s, (221, 255, 214), p, 11)
        p = self.center(self.exit)
        rect(
            s,
            self.accent if not self.signals else (137, 93, 78),
            (p.x - 13, p.y - 13, 26, 26),
            5,
            3,
        )
        if self.signals:
            txt(s, "×", 18, p, INK, True, "center")
        glow(s, (246, 218, 122), self.center(self.player), 10)
        txt(s, f"SEÑALES  {3 - len(self.signals)}/3", 19, (49, 142), self.accent, True)
        txt(
            s,
            f"TIEMPO  {max(0, 150 - int(self.elapsed))} s",
            19,
            (990, 142),
            INK,
            True,
            "topright",
        )
