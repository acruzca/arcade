"""Utilidades compartidas para los diez juegos. Todas las coordenadas son lógicas."""

import math
import random
from pathlib import Path

import pygame as pg

W, H = 1040, 720
AREA = pg.Rect(32, 124, 976, 548)
BG = (11, 17, 29)
PANEL = (22, 32, 49)
INK = (239, 244, 250)
MUTED = (155, 175, 195)
BORDER = (48, 65, 87)
V = pg.Vector2
ROOT = Path(__file__).resolve().parent
_fonts = {}


def font(size, bold=False):
    key = size, bold
    if key not in _fonts:
        name = "titulos.ttf" if bold else "texto.ttf"
        _fonts[key] = pg.font.Font(str(ROOT / "assets" / name), size)
    return _fonts[key]


def txt(s, string, size, pos, color=INK, bold=False, anchor="topleft"):
    im = font(size, bold).render(str(string), True, color)
    rect = im.get_rect(**{anchor: (round(pos[0]), round(pos[1]))})
    s.blit(im, rect)
    return rect


def rect(s, color, r, radius=0, width=0):
    pg.draw.rect(s, color, r, width, border_radius=radius)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def direction(keys):
    d = V(
        int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT]),
        int(keys[pg.K_s] or keys[pg.K_DOWN]) - int(keys[pg.K_w] or keys[pg.K_UP]),
    )
    return d.normalize() if d.length_squared() else d


def bounded(pos, r=16, area=AREA):
    pos.x = clamp(pos.x, area.left + r, area.right - r)
    pos.y = clamp(pos.y, area.top + r, area.bottom - r)


def grid(s, color=(28, 42, 59), step=40, area=AREA):
    for x in range(area.left, area.right, step):
        pg.draw.line(s, color, (x, area.top), (x, area.bottom))
    for y in range(area.top, area.bottom, step):
        pg.draw.line(s, color, (area.left, y), (area.right, y))


def glow(s, color, p, radius):
    # Halo económico sin dependencias de imágenes.
    for scale, alpha in ((2.5, 18), (1.7, 36), (1.25, 70)):
        n = max(1, int(radius * scale))
        surf = pg.Surface((n * 2 + 2, n * 2 + 2), pg.SRCALPHA)
        pg.draw.circle(surf, (*color, alpha), (n + 1, n + 1), n)
        s.blit(surf, (int(p[0]) - n - 1, int(p[1]) - n - 1))
    pg.draw.circle(s, color, p, radius)


def diamond(s, color, p, radius):
    x, y = p
    pg.draw.polygon(
        s, color, [(x, y - radius), (x + radius, y), (x, y + radius), (x - radius, y)]
    )


def bar(s, p, w, fraction, color, label=""):
    x, y = p
    if label:
        txt(s, label, 15, (x, y - 19), MUTED)
    rect(s, BORDER, (x, y, w, 8), 4)
    rect(s, color, (x, y, max(0, int(w * clamp(fraction, 0, 1))), 8), 4)


class Particles:
    def __init__(self):
        self.items = []

    def burst(self, p, color, count=14):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            self.items.append(
                [
                    V(p),
                    V(math.cos(angle), math.sin(angle)) * random.uniform(40, 190),
                    color,
                    random.uniform(0.32, 0.68),
                ]
            )

    def update(self, dt):
        for q in self.items:
            q[0] += q[1] * dt
            q[3] -= dt
        self.items = [q for q in self.items if q[3] > 0][-400:]

    def draw(self, s):
        for p, v, c, t in self.items:
            pg.draw.circle(s, mix(BG, c, min(1, t * 3)), p, max(1, int(t * 7)))


class Game:
    title = "Juego"
    genre = "ARCADE"
    accent = (85, 226, 190)
    description = ""
    controls = ""
    goal = ""

    def __init__(self):
        self.score = 0
        self.elapsed = 0
        self.finished = False
        self.won = False
        self.result = ""
        self.fx = Particles()

    def event(self, e):
        pass

    def step(self, dt, keys, mouse):
        pass

    def tick(self, dt, keys, mouse):
        if not self.finished:
            self.elapsed += dt
            self.step(dt, keys, mouse)
            self.fx.update(dt)

    def end(self, won, reason):
        if not self.finished:
            self.finished, self.won, self.result = True, won, reason
            tone(740 if won else 180, 0.22, 0.14)

    def stat(self, s, label, value, x):
        txt(s, label, 13, (x, 32), MUTED, bold=True)
        txt(s, value, 27, (x, 49), INK, bold=True)

    def hud(self, s):
        s.fill(BG)
        txt(s, self.genre, 13, (32, 20), self.accent, True)
        txt(s, self.title, 31, (32, 39), INK, True)
        self.stat(s, "PUNTOS", str(int(self.score)), 620)
        self.stat(
            s,
            "TIEMPO",
            f"{int(self.elapsed // 60):02}:{int(self.elapsed % 60):02}",
            760,
        )
        txt(s, "ESC  MENÚ", 15, (1008, 24), MUTED, True, "topright")
        txt(s, "P  PAUSA  ·  R  REINICIO", 13, (1008, 53), MUTED, False, "topright")
        pg.draw.line(s, BORDER, (32, 105), (1008, 105))
        txt(s, self.controls, 15, (32, 688), MUTED)

    def scene(self, s):
        rect(s, PANEL, AREA, 14)

    def draw(self, s):
        self.hud(s)
        s.set_clip(AREA)
        self.scene(s)
        self.fx.draw(s)
        s.set_clip(None)
        rect(s, BORDER, AREA, 14, 1)


_sounds = {}
_audio_enabled = True


def toggle_audio():
    global _audio_enabled
    _audio_enabled = not _audio_enabled
    if not _audio_enabled and pg.mixer.get_init():
        pg.mixer.stop()
    return _audio_enabled


def tone(hz=440, duration=0.10, volume=0.20):
    """Tonos originales, sintetizados; el juego funciona también sin audio."""
    if not _audio_enabled or not pg.mixer.get_init():
        return
    key = (hz, duration, volume)
    if key not in _sounds:
        from array import array

        rate, fmt, channels = pg.mixer.get_init()
        if fmt != -16:
            return
        samples = array("h")
        n = int(rate * duration)
        for i in range(n):
            ramp = min(1, i / (rate * 0.008), (n - i) / (rate * 0.025))
            v = int(32767 * volume * ramp * math.sin(math.tau * hz * i / rate))
            samples.extend([v] * channels)
        _sounds[key] = pg.mixer.Sound(buffer=samples)
    _sounds[key].play()
