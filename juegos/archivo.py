import math
import random

import pygame as pg

from motor import *


class Archivo(Game):
    title = "Archivo de ecos"
    genre = "MEMORIA VISUAL"
    accent = (254, 180, 118)
    description = "Reconstruye un archivo de símbolos encontrando las diez parejas."
    controls = "Clic: revelar tarjeta   ·   Encuentra dos símbolos iguales"
    goal = "Completa las diez parejas antes de que transcurran 120 segundos."

    def __init__(self):
        super().__init__()
        self.values = list(range(10)) * 2
        random.shuffle(self.values)
        self.cards = [
            pg.Rect(
                AREA.left + 98 + (i % 5) * 158, AREA.top + 65 + (i // 5) * 116, 146, 104
            )
            for i in range(20)
        ]
        self.selected = []
        self.matched = set()
        self.delay = 0
        self.moves = 0
        self.colors = [
            (255, 152, 125),
            (242, 199, 97),
            (110, 223, 160),
            (104, 193, 245),
            (180, 153, 252),
            (247, 122, 177),
            (99, 219, 218),
            (207, 224, 120),
            (238, 165, 216),
            (175, 201, 246),
        ]

    def event(self, e):
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and len(self.selected) < 2:
            for i, r in enumerate(self.cards):
                if (
                    r.collidepoint(e.pos)
                    and i not in self.matched
                    and i not in self.selected
                ):
                    self.selected.append(i)
                    if len(self.selected) == 2:
                        self.moves += 1
                        a, b = self.selected
                        if self.values[a] == self.values[b]:
                            self.matched.update((a, b))
                            self.selected = []
                            self.score += 100
                            self.fx.burst(r.center, self.colors[self.values[i]])
                            tone(600, 0.09, 0.12)
                        else:
                            self.delay = 0.75
                    break

    def step(self, dt, keys, mouse):
        if self.delay > 0:
            self.delay -= dt
            if self.delay <= 0:
                self.selected = []
        if len(self.matched) == 20:
            self.score += max(0, int(120 - self.elapsed) * 5)
            self.end(True, "Archivo recuperado.")
        elif self.elapsed >= 120:
            self.end(False, "Se ha agotado el tiempo del archivo.")

    def symbol(self, s, n, p):
        c = self.colors[n]
        x, y = p
        if n < 5:
            count = n + 3
            pts = [
                (
                    x + 26 * math.cos(-math.pi / 2 + i * math.tau / count),
                    y + 26 * math.sin(-math.pi / 2 + i * math.tau / count),
                )
                for i in range(count)
            ]
            pg.draw.polygon(s, c, pts, 4)
            pg.draw.circle(s, c, p, 6)
        elif n == 5:
            for i in range(4):
                pg.draw.circle(s, c, V(p) + V(0, -15).rotate(i * 90), 10, 3)
        elif n == 6:
            pg.draw.circle(s, c, p, 25, 4)
            pg.draw.circle(s, c, p, 12, 4)
        elif n == 7:
            for i in range(3):
                pg.draw.line(
                    s, c, (x - 24, y - 17 + i * 17), (x + 24, y - 17 + i * 17), 4
                )
        elif n == 8:
            pg.draw.line(s, c, (x - 22, y + 22), (x + 22, y - 22), 5)
            pg.draw.line(s, c, (x - 22, y - 22), (x + 22, y + 22), 5)
        else:
            for i in range(5):
                pg.draw.circle(s, c, V(p) + V(0, -19).rotate(i * 72), 6)

    def scene(self, s):
        s.fill((35, 27, 42), AREA)
        txt(s, f"PAREJAS  {len(self.matched) // 2}/10", 19, (49, 142), INK, True)
        txt(
            s, f"INTENTOS  {self.moves}", 19, (AREA.centerx, 142), MUTED, True, "midtop"
        )
        txt(
            s,
            f"TIEMPO  {max(0, 120 - int(self.elapsed))} s",
            19,
            (990, 142),
            self.accent,
            True,
            "topright",
        )
        for i, r in enumerate(self.cards):
            visible = i in self.selected or i in self.matched
            if visible:
                c = self.colors[self.values[i]]
                rect(s, mix((46, 42, 61), c, 0.16), r, 12)
                rect(s, c, r, 12, 2)
                self.symbol(s, self.values[i], r.center)
                if i in self.matched:
                    pg.draw.lines(
                        s,
                        c,
                        False,
                        [
                            (r.right - 26, r.top + 15),
                            (r.right - 21, r.top + 20),
                            (r.right - 12, r.top + 10),
                        ],
                        3,
                    )
            else:
                rect(s, (54, 47, 70), r, 12)
                rect(s, (95, 82, 119), r, 12, 1)
                pg.draw.circle(s, (100, 83, 130), r.center, 21, 2)
                diamond(s, (171, 148, 199), r.center, 9)
