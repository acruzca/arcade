import math
import random

import pygame as pg

from motor import *


class Marea(Game):
    title = "Marea viva"
    genre = "EXPLORACIÓN SUBMARINA"
    accent = (81, 201, 255)
    description = "Explora el arrecife, recoge perlas y esquiva las medusas."
    controls = "WASD / flechas: nadar   ·   Acércate a las perlas y a las burbujas"
    goal = "Consigue 18 perlas. Las burbujas recuperan oxígeno."

    def __init__(self):
        super().__init__()
        self.p = V(AREA.center)
        self.oxygen = 100
        self.collected = 0
        self.inv = 0
        self.items = []
        self.jellies = []
        self.spawn = 0
        for i in range(7):
            self.items.append([self.location(), False])
        for i in range(5):
            self.jellies.append(
                [
                    self.location(),
                    random.choice([-1, 1]) * random.uniform(52, 88),
                    random.random() * 6,
                ]
            )

    def location(self):
        return V(
            random.randint(AREA.left + 40, AREA.right - 40),
            random.randint(AREA.top + 75, AREA.bottom - 40),
        )

    def step(self, dt, keys, mouse):
        self.p += direction(keys) * 240 * dt
        bounded(self.p, 23)
        self.oxygen -= dt * 1.6
        self.inv = max(0, self.inv - dt)
        self.spawn -= dt
        if self.spawn <= 0 and len(self.items) < 11:
            self.items.append([self.location(), random.random() < 0.30])
            self.spawn = 1.1
        for it in self.items[:]:
            if self.p.distance_to(it[0]) < 31:
                self.items.remove(it)
                if it[1]:
                    self.oxygen = min(100, self.oxygen + 23)
                else:
                    self.collected += 1
                    self.score += 100
                self.fx.burst(it[0], self.accent, 10)
                tone(620 if not it[1] else 440, 0.08, 0.13)
        for j in self.jellies:
            j[0].x += j[1] * dt
            j[0].y += math.sin(self.elapsed * 1.8 + j[2]) * 30 * dt
            if not AREA.left + 25 < j[0].x < AREA.right - 25:
                j[1] *= -1
            bounded(j[0], 25)
            if self.p.distance_to(j[0]) < 38 and self.inv <= 0:
                self.oxygen -= 24
                self.inv = 1.2
                self.fx.burst(self.p, (255, 128, 175))
        if self.oxygen <= 0:
            self.end(False, "Te has quedado sin oxígeno.")
        elif self.collected >= 18:
            self.end(True, "¡El arrecife está a salvo!")

    def scene(self, s):
        for i in range(0, AREA.height, 4):
            rect(
                s,
                mix((18, 70, 102), (9, 29, 53), i / AREA.height),
                (AREA.left, AREA.top + i, AREA.width, 4),
            )
        for x in range(58, 1000, 45):
            points = [
                (x + math.sin(i * 0.65 + x + self.elapsed) * 10, AREA.bottom - i * 10)
                for i in range(8)
            ]
            pg.draw.lines(s, (25, 107, 117), False, points, 5)
        for p, b in self.items:
            if b:
                pg.draw.circle(s, (148, 232, 255), p, 14, 2)
                pg.draw.circle(s, INK, p + V(-4, -5), 3)
            else:
                glow(s, (255, 215, 146), p, 8)
                pg.draw.circle(s, INK, p + V(-2, -3), 3)
        for p, vel, phase in self.jellies:
            pg.draw.ellipse(s, (216, 105, 173), (p.x - 21, p.y - 17, 42, 26))
            for i in range(5):
                points = [
                    (
                        p.x
                        - 17
                        + i * 8
                        + math.sin(k * 0.7 + self.elapsed * 4 + phase) * 5,
                        p.y + 5 + k * 6,
                    )
                    for k in range(5)
                ]
                pg.draw.lines(s, (240, 145, 194), False, points, 3)
        if not self.inv or int(self.inv * 12) % 2:
            pg.draw.ellipse(s, (255, 174, 79), (self.p.x - 22, self.p.y - 14, 44, 28))
            pg.draw.circle(s, (36, 80, 110), self.p + V(7, 0), 10)
            pg.draw.circle(s, (193, 241, 250), self.p + V(9, -3), 4)
            rect(s, (222, 133, 61), (self.p.x - 26, self.p.y - 7, 12, 14), 4)
        txt(s, f"PERLAS  {self.collected}/18", 19, (49, 142), INK, True)
        bar(
            s,
            (770, 160),
            210,
            self.oxygen / 100,
            self.accent,
            f"OXÍGENO  {max(0, int(self.oxygen))}%",
        )
