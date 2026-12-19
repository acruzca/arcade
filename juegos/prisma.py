import random

import pygame as pg

from motor import *


class Prisma(Game):
    title = "Prisma de choque"
    genre = "PRECISIÓN Y REBOTES"
    accent = (203, 145, 255)
    description = "Redirige una esfera luminosa para desactivar una matriz de prismas."
    controls = "Ratón o A/D / flechas: mover   ·   Espacio: lanzar esfera"
    goal = "Desactiva toda la matriz de prismas con tres esferas."

    def __init__(self):
        super().__init__()
        self.paddle = pg.Rect(AREA.centerx - 65, AREA.bottom - 37, 130, 16)
        self.ball = V(self.paddle.centerx, self.paddle.top - 12)
        self.vel = V(200, -320)
        self.launched = False
        self.lives = 3
        self.last_mouse = None
        self.blocks = []
        palette = [
            (235, 110, 171),
            (216, 137, 231),
            (146, 151, 248),
            (96, 211, 239),
            (104, 222, 184),
        ]
        for row in range(5):
            for col in range(10):
                hp = 2 if row < 2 and col % 3 == 0 else 1
                self.blocks.append(
                    [
                        pg.Rect(
                            AREA.left + 45 + col * 90, AREA.top + 70 + row * 40, 82, 30
                        ),
                        palette[row],
                        hp,
                    ]
                )

    def event(self, e):
        if e.type == pg.KEYDOWN and e.key == pg.K_SPACE:
            self.launched = True

    def step(self, dt, keys, mouse):
        d = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT])
        if d:
            self.paddle.centerx += round(d * 500 * dt)
        elif self.last_mouse is None or mouse != self.last_mouse:
            self.paddle.centerx = mouse[0]
        self.last_mouse = mouse
        self.paddle.clamp_ip(AREA)
        if not self.launched:
            self.ball = V(self.paddle.centerx, self.paddle.top - 12)
            return
        for _ in range(4):
            prev = V(self.ball)
            self.ball += self.vel * dt / 4
            if self.ball.x < AREA.left + 10:
                self.ball.x = AREA.left + 10
                self.vel.x = abs(self.vel.x)
            if self.ball.x > AREA.right - 10:
                self.ball.x = AREA.right - 10
                self.vel.x = -abs(self.vel.x)
            if self.ball.y < AREA.top + 10:
                self.ball.y = AREA.top + 10
                self.vel.y = abs(self.vel.y)
            if self.vel.y > 0 and self.paddle.inflate(18, 18).collidepoint(self.ball):
                f = clamp(
                    (self.ball.x - self.paddle.centerx) / (self.paddle.width / 2), -1, 1
                )
                speed = min(620, self.vel.length() * 1.025)
                self.vel = V(f * 0.85, -1).normalize() * speed
                self.ball.y = self.paddle.top - 11
            for b in self.blocks[:]:
                if b[0].inflate(18, 18).collidepoint(self.ball):
                    if prev.y < b[0].top - 8 or prev.y > b[0].bottom + 8:
                        self.vel.y *= -1
                    else:
                        self.vel.x *= -1
                    self.ball = prev
                    b[2] -= 1
                    tone(420 if b[2] else 560, 0.045, 0.09)
                    if not b[2]:
                        self.blocks.remove(b)
                        self.score += 50
                        self.fx.burst(b[0].center, b[1])
                    else:
                        self.score += 10
                    break
            if self.ball.y > AREA.bottom + 15:
                self.lives -= 1
                self.launched = False
                self.vel = V(random.choice([-200, 200]), -320)
                if self.lives <= 0:
                    self.end(False, "No quedan esferas.")
                return
        if not self.blocks:
            self.end(True, "¡Matriz de prismas desactivada!")

    def scene(self, s):
        s.fill((21, 21, 45), AREA)
        grid(s, (36, 34, 65), 45)
        for r, c, hp in self.blocks:
            rect(s, mix(c, BG, 0.3 if hp == 2 else 0.05), r, 6)
            rect(s, c, r, 6, 2)
            if hp == 2:
                rect(s, (245, 236, 255), r.inflate(-48, -14), 4)
        rect(s, self.accent, self.paddle, 8)
        rect(s, INK, self.paddle.inflate(-20, -10), 4)
        glow(s, INK, self.ball, 9)
        txt(s, f"PRISMAS  {len(self.blocks)}", 19, (49, 142), INK, True)
        txt(
            s,
            "ESFERAS  " + f"{self.lives}/3",
            19,
            (990, 142),
            self.accent,
            True,
            "topright",
        )
        if not self.launched and not self.finished:
            txt(
                s,
                "ESPACIO PARA LANZAR",
                22,
                (AREA.centerx, AREA.bottom - 115),
                INK,
                True,
                "center",
            )
