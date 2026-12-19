import random

import pygame as pg

from motor import *


class Pulso(Game):
    title = "Pulso sináptico"
    genre = "RITMO Y REFLEJOS"
    accent = (142, 165, 255)
    description = "Sincroniza impulsos visuales en cuatro canales neuronales."
    controls = "D / F / J / K: pulsar el canal cuando el impulso cruza la línea"
    goal = (
        "Acierta al menos el 70% de los 48 impulsos. Encadena para obtener más puntos."
    )

    def __init__(self):
        super().__init__()
        rng = random.Random(741)
        self.notes = [[2.4 + i * 0.52, rng.randrange(4), False] for i in range(48)]
        self.colors = [
            (107, 222, 247),
            (168, 150, 255),
            (248, 135, 190),
            (255, 196, 101),
        ]
        self.hit = 0
        self.miss = 0
        self.combo = 0
        self.best = 0
        self.flash = [0] * 4
        self.status = "Prepárate"
        self.hit_y = 565
        self.lane_x = [310, 450, 590, 730]

    def event(self, e):
        mapping = {pg.K_d: 0, pg.K_f: 1, pg.K_j: 2, pg.K_k: 3}
        if e.type == pg.KEYDOWN and e.key in mapping:
            lane = mapping[e.key]
            self.flash[lane] = 0.18
            candidates = [
                n
                for n in self.notes
                if not n[2] and n[1] == lane and abs(n[0] - self.elapsed) <= 0.23
            ]
            if candidates:
                n = min(candidates, key=lambda x: abs(x[0] - self.elapsed))
                delta = abs(n[0] - self.elapsed)
                n[2] = True
                self.hit += 1
                self.combo += 1
                self.best = max(self.best, self.combo)
                self.score += (130 if delta < 0.075 else 80) + self.combo * 4
                self.status = "PERFECTO" if delta < 0.075 else "BIEN"
                self.fx.burst((self.lane_x[lane], self.hit_y), self.colors[lane], 12)
                tone([330, 440, 554, 660][lane], 0.1)
            else:
                self.combo = 0
                self.status = "FUERA DE TIEMPO"

    def step(self, dt, keys, mouse):
        self.flash = [max(0, f - dt) for f in self.flash]
        for n in self.notes:
            if not n[2] and self.elapsed > n[0] + 0.23:
                n[2] = True
                self.miss += 1
                self.combo = 0
                self.status = "PERDIDO"
        if self.hit + self.miss == len(self.notes):
            rate = self.hit / len(self.notes)
            self.end(rate >= 0.7, f"Precisión: {rate:.0%} · Mejor racha: {self.best}")

    def scene(self, s):
        s.fill((21, 22, 47), AREA)
        for i, x in enumerate(self.lane_x):
            rect(
                s,
                mix((35, 38, 64), self.colors[i], 0.25 if self.flash[i] else 0.06),
                (x - 60, AREA.top + 47, 120, 474),
                10,
            )
            pg.draw.line(
                s, self.colors[i], (x - 60, self.hit_y), (x + 60, self.hit_y), 4
            )
            rect(s, self.colors[i], (x - 27, self.hit_y + 40, 54, 39), 8)
            txt(s, "DFJK"[i], 26, (x, self.hit_y + 60), BG, True, "center")
        for time, lane, done in self.notes:
            if done:
                continue
            y = self.hit_y - (time - self.elapsed) * 235
            x = self.lane_x[lane]
            if AREA.top + 34 < y < AREA.bottom - 61:
                rect(s, self.colors[lane], (x - 46, y - 13, 92, 26), 10)
                rect(s, INK, (x - 26, y - 3, 52, 6), 3)
        txt(s, f"ACIERTOS  {self.hit}/48", 19, (49, 142), INK, True)
        txt(s, f"RACHA  ×{self.combo}", 19, (990, 142), self.accent, True, "topright")
        txt(s, self.status, 22, (AREA.centerx, AREA.top + 21), INK, True, "midtop")
        txt(s, "Precisión", 17, (58, 230), MUTED)
        value = self.hit / max(1, self.hit + self.miss)
        txt(s, f"{value:.0%}", 30, (58, 254), INK, True)
        bar(s, (58, 300), 150, value, self.accent)
