import math
import random

import pygame as pg

from motor import *


class Orbita(Game):
    title = "Órbita de rescate"
    genre = "ACCIÓN ESPACIAL"
    accent = (99, 234, 222)
    description = "Rescata balizas de energía en una órbita invadida por drones."
    controls = (
        "WASD / flechas: mover   ·   Ratón: apuntar   ·   Clic / espacio: disparar"
    )
    goal = "Recoge 12 balizas antes de perder tus tres escudos."

    def __init__(self):
        super().__init__()
        self.p = V(AREA.center)
        self.aim = V(1, 0)
        self.lives = 3
        self.inv = 0
        self.cool = 0
        self.spawn = 0.5
        self.bullets = []
        self.foes = []
        self.gems = []
        self.saved = 0
        self.stars = [
            (
                random.randrange(AREA.left, AREA.right),
                random.randrange(AREA.top, AREA.bottom),
                random.randint(1, 3),
            )
            for _ in range(110)
        ]

    def step(self, dt, keys, mouse):
        self.p += direction(keys) * 270 * dt
        bounded(self.p, 22)
        d = V(mouse) - self.p
        if d.length_squared() > 4:
            self.aim = d.normalize()
        self.cool -= dt
        self.inv = max(0, self.inv - dt)
        if (keys[pg.K_SPACE] or pg.mouse.get_pressed()[0]) and self.cool <= 0:
            self.bullets.append([self.p + self.aim * 24, self.aim * 620, 1.8])
            self.cool = 0.15
        self.spawn -= dt
        if self.spawn <= 0:
            side = random.randint(0, 3)
            x = random.randrange(AREA.left + 10, AREA.right - 10)
            y = random.randrange(AREA.top + 10, AREA.bottom - 10)
            p = V(
                (AREA.left - 15, y)
                if side == 0
                else (AREA.right + 15, y)
                if side == 1
                else (x, AREA.top - 15)
                if side == 2
                else (x, AREA.bottom + 15)
            )
            self.foes.append([p, random.uniform(75, 115) + self.elapsed * 0.75])
            self.spawn = max(0.36, 1.0 - self.elapsed * 0.009)
        for b in self.bullets[:]:
            b[0] += b[1] * dt
            b[2] -= dt
            if b[2] <= 0 or not AREA.inflate(30, 30).collidepoint(b[0]):
                self.bullets.remove(b)
                continue
            for foe in self.foes[:]:
                if b[0].distance_to(foe[0]) < 21:
                    self.foes.remove(foe)
                    self.bullets.remove(b)
                    gem = V(foe[0])
                    bounded(gem, 18)
                    self.gems.append(gem)
                    self.score += 25
                    self.fx.burst(foe[0], self.accent)
                    tone(250, 0.06, 0.10)
                    break
        for foe in self.foes[:]:
            d = self.p - foe[0]
            if d.length_squared():
                foe[0] += d.normalize() * foe[1] * dt
            if d.length() < 31:
                self.foes.remove(foe)
                if self.inv == 0:
                    self.lives -= 1
                    self.inv = 1.5
                    self.fx.burst(self.p, (255, 112, 133))
        for gem in self.gems[:]:
            if self.p.distance_to(gem) < 32:
                self.gems.remove(gem)
                self.saved += 1
                self.score += 100
                self.fx.burst(gem, self.accent)
                tone(660, 0.1, 0.13)
        if self.lives <= 0:
            self.end(False, "Los escudos se han agotado.")
        elif self.saved >= 12:
            self.end(True, "Las doce balizas están a salvo.")

    def scene(self, s):
        s.fill((10, 20, 38), AREA)
        for x, y, r in self.stars:
            pg.draw.circle(
                s, (45 + r * 20, 66 + r * 18, 90 + r * 15), (x, y), 1 if r < 3 else 2
            )
        pg.draw.circle(s, (31, 65, 84), AREA.center, 225, 2)
        pg.draw.circle(s, (22, 45, 68), AREA.center, 240, 1)
        for p in self.gems:
            glow(s, self.accent, p, 6)
            diamond(s, (225, 255, 255), p, 9)
        for p, v, t in self.bullets:
            pg.draw.line(s, self.accent, p, p - v * 0.018, 4)
        for p, speed in self.foes:
            ang = math.atan2(self.p.y - p.y, self.p.x - p.x)
            pts = [
                p
                + V(math.cos(ang + i * math.tau / 6), math.sin(ang + i * math.tau / 6))
                * 18
                for i in range(6)
            ]
            pg.draw.polygon(s, (118, 46, 74), pts)
            pg.draw.polygon(s, (255, 112, 133), pts, 2)
            pg.draw.circle(s, (255, 185, 158), p, 5)
        if not self.inv or int(self.inv * 12) % 2:
            a = self.aim
            side = a.rotate(90)
            pts = [
                self.p + a * 24,
                self.p - a * 16 + side * 16,
                self.p - a * 9,
                self.p - a * 16 - side * 16,
            ]
            pg.draw.polygon(s, self.accent, pts)
            pg.draw.polygon(s, INK, pts, 2)
            glow(s, (75, 175, 255), self.p - a * 16, 4)
        txt(s, f"BALIZAS  {self.saved}/12", 19, (49, 142), self.accent, True)
        txt(s, "ESCUDOS  " + f"{self.lives}/3", 19, (990, 142), INK, True, "topright")
