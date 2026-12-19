import math

import pygame as pg

from motor import *


class Cumbre(Game):
    title = "Cumbre de ceniza"
    genre = "PLATAFORMAS"
    accent = (255, 139, 92)
    description = "Salta entre terrazas volcánicas para alcanzar el observatorio."
    controls = "A/D o flechas: correr   ·   Espacio / W / ↑: saltar"
    goal = "Llega al observatorio con al menos 6 cristales. Tienes 3 intentos."

    def __init__(self):
        super().__init__()
        self.platforms = [pg.Rect(105, 1070, 220, 18)]
        centers = [365, 520, 690, 825, 660, 480, 310, 465, 630, 800]
        for i, x in enumerate(centers):
            self.platforms.append(pg.Rect(x - 82, 975 - i * 95, 164, 18))
        self.p = V(215, 1054)
        self.vy = 0
        self.on = True
        self.cam = 540
        self.crystals = set(range(1, 10))
        self.total = 0
        self.lives = 3
        self.checkpoint = 0
        self.jump = False

    def event(self, e):
        if e.type == pg.KEYDOWN and e.key in (pg.K_SPACE, pg.K_w, pg.K_UP):
            self.jump = True

    def step(self, dt, keys, mouse):
        vx = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(
            keys[pg.K_a] or keys[pg.K_LEFT]
        )
        self.p.x = clamp(self.p.x + vx * 305 * dt, AREA.left + 18, AREA.right - 18)
        if self.jump and self.on:
            self.vy = -570
            self.on = False
            tone(350, 0.07, 0.08)
        self.jump = False
        old = self.p.y + 16
        self.vy += 1250 * dt
        self.p.y += self.vy * dt
        self.on = False
        if self.vy >= 0:
            for i, pl in enumerate(self.platforms):
                if (
                    old <= pl.top <= self.p.y + 16
                    and pl.left - 14 < self.p.x < pl.right + 14
                ):
                    self.p.y = pl.top - 16
                    self.vy = 0
                    self.on = True
                    self.checkpoint = max(self.checkpoint, i)
                    if i in self.crystals:
                        self.crystals.remove(i)
                        self.total += 1
                        self.score += 100
                        self.fx.burst(
                            (self.p.x, self.p.y - self.cam + AREA.top), self.accent
                        )
                    if i == len(self.platforms) - 1 and self.total >= 6:
                        self.score += 300
                        self.end(True, "¡El observatorio vuelve a funcionar!")
                    break
        target = self.p.y - 360
        self.cam = clamp(self.cam + (target - self.cam) * min(1, dt * 7), -95, 650)
        if self.p.y > self.platforms[self.checkpoint].y + 340:
            self.lives -= 1
            if self.lives <= 0:
                self.end(False, "La montaña ha agotado tus intentos.")
            else:
                pl = self.platforms[self.checkpoint]
                self.p = V(pl.centerx, pl.top - 16)
                self.vy = 0
                self.cam = clamp(self.p.y - 360, -95, 650)

    def scene(self, s):
        for i in range(0, AREA.height, 5):
            rect(
                s,
                mix((61, 32, 55), (45, 25, 38), i / AREA.height),
                (AREA.left, AREA.top + i, AREA.width, 5),
            )
        for i in range(5):
            x = AREA.left + i * 240
            pg.draw.polygon(
                s,
                (76, 44, 55),
                [
                    (x - 90, AREA.bottom),
                    (x + 50, AREA.top + 120 + math.sin(i * 12) * 130),
                    (x + 200, AREA.bottom),
                ],
            )
        for i, pl in enumerate(self.platforms):
            r = pl.move(0, AREA.top - int(self.cam))
            rect(s, (104, 58, 66), r, 5)
            rect(s, self.accent, (r.left, r.top, r.width, 5), 3)
            if i in self.crystals:
                pp = (r.centerx, r.top - 26 + math.sin(self.elapsed * 4 + i) * 4)
                glow(s, (255, 197, 105), pp, 7)
                diamond(s, INK, pp, 12)
            if i == len(self.platforms) - 1:
                pg.draw.rect(
                    s,
                    (79, 64, 96),
                    (r.centerx - 36, r.top - 57, 72, 57),
                    border_radius=7,
                )
                pg.draw.arc(s, INK, (r.centerx - 32, r.top - 88, 64, 64), 0, math.pi, 3)
                txt(s, "META", (17), (r.centerx, r.top - 45), INK, True, "midtop")
        x, y = self.p.x, self.p.y - self.cam + AREA.top
        rect(s, (250, 167, 90), (x - 14, y - 16, 28, 32), 7)
        rect(s, (41, 51, 73), (x - 9, y - 12, 18, 11), 4)
        rect(s, INK, (x - 8, y + 12, 16, 5), 3)
        txt(s, f"CRISTALES  {self.total}/6", 19, (49, 142), INK, True)
        txt(
            s,
            "INTENTOS  " + f"{self.lives}/3",
            19,
            (990, 142),
            self.accent,
            True,
            "topright",
        )
