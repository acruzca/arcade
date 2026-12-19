import pygame as pg

from motor import *


class Jardin(Game):
    title = "Jardín guardián"
    genre = "ESTRATEGIA / DEFENSA"
    accent = (133, 225, 137)
    description = (
        "Protege el invernadero con torres de semillas contra insectos invasores."
    )
    controls = "Clic: construir torre (40)   ·   Clic derecho: mejorar torre (35)   ·   Espacio: oleada"
    goal = "Supera las cinco oleadas sin perder el corazón del jardín."

    def __init__(self):
        super().__init__()
        self.cell = 62
        self.origin = V(84, 186)
        self.cols = 14
        self.rows = 7
        self.path = (
            [(c, 1) for c in range(6)]
            + [(5, 2), (5, 3), (5, 4)]
            + [(c, 4) for c in range(6, 11)]
            + [(10, 3), (10, 2)]
            + [(c, 2) for c in range(11, 14)]
        )
        self.points = [self.center(c, r) for c, r in self.path]
        self.towers = {}
        self.enemies = []
        self.shots = []
        self.credits = 155
        self.health = 10
        self.wave = 0
        self.left = 0
        self.timer = 0
        self.active = False
        self.message = "Construye tus primeras torres y pulsa ESPACIO."

    def center(self, c, r):
        return self.origin + V((c + 0.5) * self.cell, (r + 0.5) * self.cell)

    def start(self):
        if not self.active and self.wave < 5:
            self.wave += 1
            self.left = 5 + self.wave * 3
            self.timer = 0.15
            self.active = True
            self.message = f"Oleada {self.wave} en marcha"

    def event(self, e):
        if e.type == pg.KEYDOWN and e.key == pg.K_SPACE:
            self.start()
        if e.type == pg.MOUSEBUTTONDOWN:
            c = int((e.pos[0] - self.origin.x) // self.cell)
            r = int((e.pos[1] - self.origin.y) // self.cell)
            if not (0 <= c < self.cols and 0 <= r < self.rows) or (c, r) in self.path:
                return
            k = (c, r)
            if e.button == 1 and k not in self.towers and self.credits >= 40:
                self.towers[k] = [1, 0]
                self.credits -= 40
                self.message = "Torre construida."
            elif (
                e.button == 3
                and k in self.towers
                and self.towers[k][0] < 3
                and self.credits >= 35
            ):
                self.towers[k][0] += 1
                self.credits -= 35
                self.message = "Torre mejorada."

    def step(self, dt, keys, mouse):
        if self.active and self.left:
            self.timer -= dt
            if self.timer <= 0:
                hp = 42 + self.wave * 14
                self.enemies.append([V(self.points[0]), 1, hp, hp, 58 + self.wave * 9])
                self.left -= 1
                self.timer = max(0.38, 0.85 - self.wave * 0.07)
        for enemy in self.enemies[:]:
            p = enemy[0]
            target = self.points[enemy[1]]
            d = target - p
            if d.length() <= enemy[4] * dt:
                p.update(target)
                enemy[1] += 1
                if enemy[1] >= len(self.points):
                    self.enemies.remove(enemy)
                    self.health -= 1
                    self.fx.burst(p, (255, 112, 133))
            else:
                p += d.normalize() * enemy[4] * dt
        for (c, r), t in self.towers.items():
            t[1] -= dt
            if t[1] <= 0:
                p = self.center(c, r)
                targets = [
                    e for e in self.enemies if e[0].distance_to(p) < 115 + 25 * t[0]
                ]
                if targets:
                    e = max(targets, key=lambda x: x[1])
                    e[2] -= 18 + 12 * t[0]
                    t[1] = 0.62 - t[0] * 0.1
                    self.shots.append([p, V(e[0]), 0.13])
                    if e[2] <= 0:
                        self.enemies.remove(e)
                        self.credits += 9
                        self.score += 60
                        self.fx.burst(e[0], self.accent, 8)
                        tone(500, 0.045, 0.07)
        for shot in self.shots[:]:
            shot[2] -= dt
            if shot[2] <= 0:
                self.shots.remove(shot)
        if self.health <= 0:
            self.end(False, "El corazón del jardín ha caído.")
        elif self.active and not self.left and not self.enemies:
            self.active = False
            self.credits += 35
            self.score += 150
            if self.wave == 5:
                self.end(True, "El jardín ha resistido las cinco oleadas.")
            else:
                self.message = "Oleada superada. Mejora las torres y pulsa ESPACIO."

    def scene(self, s):
        s.fill((17, 43, 38), AREA)
        for r in range(self.rows):
            for c in range(self.cols):
                x, y = self.origin + V(c * self.cell, r * self.cell)
                k = (c, r)
                rect(
                    s,
                    (111, 81, 62) if k in self.path else (28, 65, 52),
                    (x + 2, y + 2, self.cell - 4, self.cell - 4),
                    9,
                )
                if k not in self.path and k not in self.towers:
                    pg.draw.circle(s, (45, 92, 70), self.center(c, r), 3)
        pg.draw.lines(s, (174, 122, 77), False, self.points, 4)
        for (c, r), (lv, cd) in self.towers.items():
            p = self.center(c, r)
            pg.draw.circle(s, (51, 108, 76), p, 23)
            for i in range(5):
                d = V(0, -11).rotate(i * 72)
                pg.draw.circle(s, self.accent, p + d, 8)
            pg.draw.circle(s, (255, 208, 108), p, 8)
            txt(s, lv, 12, p, BG, True, "center")
        for p, index, hp, mx, speed in self.enemies:
            pg.draw.ellipse(s, (225, 103, 103), (p.x - 13, p.y - 10, 26, 20))
            pg.draw.circle(s, (100, 40, 58), p, 6)
            bar(s, (p.x - 14, p.y - 17), 28, hp / mx, (255, 149, 136))
        for a, b, t in self.shots:
            pg.draw.line(s, (210, 255, 158), a, b, 3)
        txt(s, f"SEMILLAS  {self.credits}", 19, (49, 142), self.accent, True)
        txt(s, f"OLEADA  {self.wave}/5", 19, (AREA.centerx, 142), INK, True, "midtop")
        txt(s, f"CORAZÓN  {self.health}/10", 19, (990, 142), INK, True, "topright")
        txt(s, self.message, 18, (AREA.centerx, 642), INK, False, "midtop")
