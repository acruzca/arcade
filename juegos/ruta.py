import random

import pygame as pg

from motor import *


class Ruta(Game):
    title = "Ruta vectorial"
    genre = "CONDUCCIÓN"
    accent = (255, 194, 81)
    description = "Cruza la autopista nocturna esquivando vehículos y tomando energía."
    controls = "A/D o flechas: cambiar de carril   ·   W/↑: turbo   ·   S/↓: frenar"
    goal = "Recorre 2.000 m evitando tres impactos."

    def __init__(self):
        super().__init__()
        self.road = pg.Rect(252, AREA.top, 536, AREA.height)
        self.lane = 1
        self.x = self.cx(1)
        self.y = AREA.bottom - 82
        self.dist = 0
        self.lives = 3
        self.inv = 0
        self.spawn = 0.3
        self.items = []

    def cx(self, l):
        return self.road.left + (l + 0.5) * self.road.width / 4

    def event(self, e):
        if e.type == pg.KEYDOWN:
            if e.key in (pg.K_a, pg.K_LEFT):
                self.lane = max(0, self.lane - 1)
            if e.key in (pg.K_d, pg.K_RIGHT):
                self.lane = min(3, self.lane + 1)

    def step(self, dt, keys, mouse):
        speed = 340 + (
            130
            if keys[pg.K_w] or keys[pg.K_UP]
            else -130
            if keys[pg.K_s] or keys[pg.K_DOWN]
            else 0
        )
        self.dist += speed * dt / 8
        self.score = max(self.score, int(self.dist))
        self.x += (self.cx(self.lane) - self.x) * min(1, dt * 12)
        self.inv = max(0, self.inv - dt)
        self.spawn -= dt
        if self.spawn <= 0:
            self.items.append(
                [random.randrange(4), AREA.top - 65, random.random() < 0.22]
            )
            self.spawn = max(0.48, 0.98 - self.dist / 4300)
        for ob in self.items[:]:
            ob[1] += speed * dt
            if ob[1] > AREA.bottom + 70:
                self.items.remove(ob)
                continue
            if abs(self.cx(ob[0]) - self.x) < 48 and abs(ob[1] - self.y) < 54:
                self.items.remove(ob)
                if ob[2]:
                    self.dist += 65
                    self.fx.burst((self.x, self.y), self.accent)
                    tone(550, 0.09, 0.13)
                elif not self.inv:
                    self.lives -= 1
                    self.inv = 1.6
                    self.fx.burst((self.x, self.y), (255, 100, 110))
        if self.lives <= 0:
            self.end(False, "El vehículo ha sufrido demasiados impactos.")
        elif self.dist >= 2000:
            self.end(True, "¡Has completado el recorrido!")

    def car(self, s, x, y, color):
        rect(s, (14, 23, 37), (x - 28, y - 45, 56, 90), 13)
        rect(s, color, (x - 23, y - 43, 46, 86), 12)
        rect(s, (40, 64, 78), (x - 17, y - 18, 34, 32), 6)
        for dx in (-15, 15):
            rect(s, (255, 240, 187), (x + dx - 5, y - 39, 10, 8), 3)
            rect(s, (255, 80, 95), (x + dx - 5, y + 31, 10, 8), 3)

    def scene(self, s):
        s.fill((13, 32, 38), AREA)
        rect(s, (33, 39, 52), self.road)
        for x in range(AREA.left + 18, AREA.right, 48):
            if not self.road.collidepoint(x, AREA.centery):
                for i in range(4):
                    yy = AREA.top + ((i * 165 + self.dist * 3 + x * 11) % AREA.height)
                    rect(s, (20, 54, 60), (x, yy, 24, 110), 4)
        for l in range(5):
            x = self.road.left + l * self.road.width / 4
            if l in (0, 4):
                pg.draw.line(s, self.accent, (x, AREA.top), (x, AREA.bottom), 4)
            else:
                for i in range(-1, 8):
                    y = AREA.top + i * 88 + (self.dist * 8) % 88
                    rect(s, (138, 150, 160), (x - 2, y, 4, 43), 2)
        for lane, y, bonus in self.items:
            if bonus:
                glow(s, self.accent, (self.cx(lane), y), 13)
                diamond(s, INK, (self.cx(lane), y), 18)
            else:
                self.car(s, self.cx(lane), y, (217, 94, 117))
        if not self.inv or int(self.inv * 12) % 2:
            self.car(s, self.x, self.y, self.accent)
        txt(s, "DISTANCIA", 17, (53, 157), MUTED, True)
        txt(s, f"{int(self.dist)} m", 29, (53, 181), INK, True)
        bar(s, (53, 229), 170, self.dist / 2000, self.accent)
        txt(s, "INTEGRIDAD", 17, (809, 157), MUTED, True)
        txt(s, f"{self.lives}/3", 29, (809, 181), self.accent, True)
