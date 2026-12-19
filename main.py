"""Arcade Nova: colección de diez juegos originales en Pygame CE."""

import argparse
import json

import pygame as pg

from juegos.archivo import Archivo
from juegos.cumbre import Cumbre
from juegos.jardin import Jardin
from juegos.laberinto import Laberinto
from juegos.marea import Marea
from juegos.orbita import Orbita
from juegos.prisma import Prisma
from juegos.pulso import Pulso
from juegos.red import Red
from juegos.ruta import Ruta
from motor import *

GAMES = {
    "orbita": Orbita,
    "marea": Marea,
    "ruta": Ruta,
    "cumbre": Cumbre,
    "prisma": Prisma,
    "jardin": Jardin,
    "archivo": Archivo,
    "pulso": Pulso,
    "laberinto": Laberinto,
    "red": Red,
}
RECORDS = ROOT / "datos" / "records.json"


def load_records(path=RECORDS):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {k: max(0, int(v)) for k, v in data.items() if k in GAMES}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def save_records(data, path=RECORDS):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
        return True
    except OSError:
        return False


def wrap_text(s, text, size, xy, width, color=INK, bold=False, line_height=None):
    f = font(size, bold)
    x, y = xy
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and f.size(trial)[0] > width:
            txt(s, line, size, (x, y), color, bold)
            y += line_height or size + 6
            line = word
        else:
            line = trial
    if line:
        txt(s, line, size, (x, y), color, bold)
        y += line_height or size + 6
    return y


def icon_game(s, index, r, c):
    """Ilustraciones vectoriales originales dibujadas a mano con primitivas Pygame."""
    rect(s, mix(BG, c, 0.13), r, 13)
    x, y = r.center
    faint = mix(BG, c, 0.42)
    if index == 0:
        pg.draw.circle(s, faint, (x, y), 26, 1)
        pg.draw.polygon(
            s, c, [(x + 25, y - 15), (x - 22, y - 1), (x - 7, y + 6), (x - 12, y + 23)]
        )
        pg.draw.circle(s, INK, (x + 7, y - 6), 4)
        pg.draw.line(s, c, (x - 23, y + 16), (x - 32, y + 24), 2)
    elif index == 1:
        pg.draw.ellipse(s, c, (x - 26, y - 11, 49, 22))
        pg.draw.circle(s, BG, (x + 11, y), 8)
        pg.draw.polygon(s, c, [(x - 28, y), (x - 37, y - 15), (x - 37, y + 15)])
        for p, n in [((x + 25, y - 21), 5), ((x + 32, y - 30), 3)]:
            pg.draw.circle(s, INK, p, n, 1)
    elif index == 2:
        rect(s, faint, (x - 28, y - 31, 56, 62), 5)
        for ty in (-27, -5, 17):
            rect(s, c, (x - 2, y + ty, 4, 12), 2)
        rect(s, c, (x + 5, y - 4, 17, 28), 5)
        rect(s, BG, (x + 8, y + 5, 11, 8), 2)
    elif index == 3:
        pg.draw.polygon(s, faint, [(x - 37, y + 27), (x - 6, y - 29), (x + 34, y + 27)])
        for xx, yy in ((x - 30, y + 14), (x - 7, y - 2), (x + 12, y - 19)):
            rect(s, c, (xx, yy, 24, 5), 2)
        diamond(s, INK, (x + 23, y - 27), 6)
    elif index == 4:
        for i in range(3):
            for j in range(2):
                rect(
                    s,
                    mix(c, INK, j * 0.28),
                    (x - 32 + i * 23, y - 24 + j * 12, 20, 9),
                    3,
                )
        pg.draw.circle(s, INK, (x + 7, y + 12), 6)
        rect(s, c, (x - 24, y + 24, 48, 7), 4)
    elif index == 5:
        for i in range(5):
            pg.draw.circle(s, c, V(x, y) + V(0, -15).rotate(i * 72), 11)
        pg.draw.circle(s, (255, 213, 101), (x, y), 9)
        pg.draw.line(s, faint, (x, y + 18), (x, y + 31), 4)
    elif index == 6:
        for dx in (-16, 16):
            rect(s, faint, (x + dx - 14, y - 23, 28, 46), 5)
            rect(s, c, (x + dx - 14, y - 23, 28, 46), 5, 1)
            diamond(s, c, (x + dx, y), 8)
    elif index == 7:
        for i, h in enumerate((16, 41, 26, 52, 32, 14)):
            rect(s, c, (x - 32 + i * 12, y - h / 2, 7, h), 3)
    elif index == 8:
        for dx, dy, xx, yy in [
            (-29, -25, 24, -25),
            (-29, -25, -29, 24),
            (-29, 24, 29, 24),
            (29, 24, 29, -7),
            (-14, -10, 14, -10),
            (-14, -10, -14, 10),
            (-14, 10, 14, 10),
        ]:
            pg.draw.line(s, c, (x + dx, y + dy), (x + xx, y + yy), 5)
        diamond(s, INK, (x + 28, y - 22), 5)
    else:
        for px, py in ((-19, -19), (19, -19), (-19, 19), (19, 19)):
            pg.draw.line(s, c, (x, y), (x + px, y + py), 4)
            pg.draw.circle(s, c, (x + px, y + py), 6)
        diamond(s, INK, (x, y), 10)


class Arcade:
    def __init__(self, initial=None, fullscreen=False):
        pg.mixer.pre_init(44100, -16, 2, 512)
        pg.init()
        flags = pg.SCALED | (pg.FULLSCREEN if fullscreen else 0)
        self.screen = pg.display.set_mode((W, H), flags)
        pg.display.set_caption("Arcade Nova | 10 juegos")
        self.clock = pg.time.Clock()
        self.records = load_records()
        self.items = list(GAMES.items())
        self.selection = 0
        self.game = None
        self.key = None
        self.mode = "menu"
        self.running = True
        self.saved = True
        self.audio = True
        self.cards = [
            pg.Rect(32 + (i % 2) * 497, 149 + (i // 2) * 103, 479, 92)
            for i in range(10)
        ]
        if initial:
            self.select(initial)

    def select(self, key):
        self.key = key
        self.game = GAMES[key]()
        self.mode = "intro"
        self.selection = list(GAMES).index(key)

    def begin(self):
        self.game = GAMES[self.key]()
        self.mode = "play"

    def event(self, e):
        if e.type == pg.QUIT:
            self.running = False
            return
        if e.type == pg.KEYDOWN and e.key == pg.K_m:
            self.audio = toggle_audio()
            return
        if e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE:
            if self.mode == "menu":
                self.running = False
            else:
                self.mode = "menu"
                self.game = None
            return
        if self.mode == "menu":
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_LEFT:
                    self.selection = (self.selection - 1) % 10
                elif e.key == pg.K_RIGHT:
                    self.selection = (self.selection + 1) % 10
                elif e.key == pg.K_UP:
                    self.selection = (self.selection - 2) % 10
                elif e.key == pg.K_DOWN:
                    self.selection = (self.selection + 2) % 10
                elif e.key in (pg.K_RETURN, pg.K_SPACE):
                    self.select(self.items[self.selection][0])
                elif pg.K_0 <= e.key <= pg.K_9:
                    self.select(self.items[(e.key - pg.K_1) % 10][0])
            elif e.type == pg.MOUSEMOTION:
                for i, r in enumerate(self.cards):
                    if r.collidepoint(e.pos):
                        self.selection = i
            elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                for i, r in enumerate(self.cards):
                    if r.collidepoint(e.pos):
                        self.select(self.items[i][0])
                        break
        elif self.mode == "intro":
            if (e.type == pg.KEYDOWN and e.key in (pg.K_RETURN, pg.K_SPACE)) or (
                e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and pg.Rect(356, 520, 328, 52).collidepoint(e.pos)
            ):
                self.begin()
        elif self.mode == "pause":
            if (
                e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and pg.Rect(356, 520, 328, 52).collidepoint(e.pos)
            ):
                self.mode = "play"
            if e.type == pg.KEYDOWN:
                if e.key in (pg.K_p, pg.K_RETURN):
                    self.mode = "play"
                elif e.key == pg.K_r:
                    self.begin()
        elif self.mode == "result":
            if (
                e.type == pg.KEYDOWN
                and e.key in (pg.K_RETURN, pg.K_r, pg.K_SPACE)
                or e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and pg.Rect(356, 520, 328, 52).collidepoint(e.pos)
            ):
                self.begin()
        elif self.mode == "play":
            if e.type == pg.KEYDOWN and e.key == pg.K_p:
                self.mode = "pause"
            elif e.type == pg.KEYDOWN and e.key == pg.K_r:
                self.begin()
            else:
                self.game.event(e)

    def update(self, dt):
        if self.mode == "play":
            self.game.tick(dt, pg.key.get_pressed(), pg.mouse.get_pos())
            if self.game.finished:
                self.mode = "result"
                score = int(self.game.score)
                if score > self.records.get(self.key, 0):
                    self.records[self.key] = score
                    self.saved = save_records(self.records)

    def menu(self):
        s = self.screen
        s.fill(BG)
        txt(s, "ARCADE", 43, (32, 20), INK, True)
        txt(s, "NOVA", 43, (218, 20), (99, 234, 222), True)
        txt(s, "Diez mundos. Diez maneras de jugar.", 18, (35, 75), MUTED)
        txt(s, "COLECCIÓN  /  01—10", 14, (1008, 33), (99, 234, 222), True, "topright")
        txt(
            s,
            "M · AUDIO " + ("ON" if self.audio else "OFF"),
            14,
            (1008, 58),
            MUTED,
            True,
            "topright",
        )
        txt(s, "SELECCIONA UN JUEGO", 14, (32, 121), MUTED, True)
        txt(s, "RÉCORDS LOCALES", 14, (1008, 121), MUTED, True, "topright")
        for i, (key, cls) in enumerate(self.items):
            r = self.cards[i]
            selected = i == self.selection
            rect(s, (31, 46, 66) if selected else PANEL, r, 15)
            rect(s, cls.accent if selected else BORDER, r, 15, 2 if selected else 1)
            icon_game(s, i, pg.Rect(r.x + 10, r.y + 10, 81, 72), cls.accent)
            x = r.x + 104
            txt(s, cls.genre, 11, (x, r.y + 10), cls.accent, True)
            txt(s, cls.title, 24, (x, r.y + 25), INK, True)
            if key in self.records:
                txt(
                    s,
                    f"Mejor  {self.records[key]:,}".replace(",", "."),
                    13,
                    (r.right - 12, r.y + 13),
                    MUTED,
                    False,
                    "topright",
                )
            # Una línea legible con la finalidad principal.
            short = [
                "Rescata balizas y esquiva drones.",
                "Encuentra perlas bajo el agua.",
                "Domina la autopista nocturna.",
                "Alcanza el observatorio volcánico.",
                "Desactiva la matriz luminosa.",
                "Protege el corazón del jardín.",
                "Reconstruye parejas de símbolos.",
                "Sincroniza cuatro canales.",
                "Recoge señales y busca la salida.",
                "Alimenta todos los nodos.",
            ][i]
            txt(s, short, 15, (x, r.y + 59), MUTED)
        pg.draw.line(s, BORDER, (32, 670), (1008, 670))
        txt(
            s,
            "Flechas: seleccionar  ·  Intro: abrir  ·  Clic: elegir  ·  1–9 / 0: acceso directo  ·  Esc: salir",
            15,
            (32, 687),
            MUTED,
        )

    def overlay(self, title, subtitle, detail, action, accent):
        s = self.screen
        shade = pg.Surface((W, H), pg.SRCALPHA)
        shade.fill((5, 10, 19, 205))
        s.blit(shade, (0, 0))
        panel = pg.Rect(225, 144, 590, 466)
        rect(s, (24, 37, 55), panel, 23)
        rect(s, accent, panel, 23, 2)
        txt(s, self.game.genre, 15, (520, 174), accent, True, "midtop")
        txt(s, title, 35, (520, 208), INK, True, "midtop")
        y = wrap_text(s, subtitle, 20, (265, 276), 510, INK, line_height=28)
        wrap_text(s, detail, 17, (265, y + 23), 510, MUTED, line_height=24)
        button = pg.Rect(356, 520, 328, 52)
        rect(s, accent, button, 13)
        txt(s, action, 20, button.center, BG, True, "center")
        txt(s, "ESC  Volver al menú", 15, (520, 586), MUTED, False, "center")

    def draw(self):
        if self.mode == "menu":
            self.menu()
        else:
            self.game.draw(self.screen)
            if self.mode == "intro":
                self.overlay(
                    self.game.title,
                    self.game.goal,
                    self.game.controls,
                    "INTRO / CLIC — JUGAR",
                    self.game.accent,
                )
            elif self.mode == "pause":
                self.overlay(
                    "Pausa",
                    "Respira. Tu partida está detenida.",
                    "P o Intro: continuar. R: reiniciar la partida.",
                    "P / INTRO — CONTINUAR",
                    self.game.accent,
                )
            elif self.mode == "result":
                extra = "" if self.saved else "  (No se pudo guardar el récord.)"
                self.overlay(
                    "Misión cumplida" if self.game.won else "Fin de partida",
                    self.game.result,
                    f"Puntuación: {int(self.game.score)}  ·  Récord: {self.records.get(self.key, 0)}{extra}",
                    "INTRO / CLIC — REINTENTAR",
                    self.game.accent,
                )
        pg.display.flip()

    def run(self):
        while self.running:
            dt = min(0.05, self.clock.tick(60) / 1000)
            for e in pg.event.get():
                self.event(e)
            self.update(dt)
            self.draw()
        pg.quit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--juego", choices=list(GAMES), help="Abrir directamente uno de los juegos"
    )
    parser.add_argument(
        "--pantalla-completa", action="store_true", help="Usar pantalla completa"
    )
    args = parser.parse_args()
    Arcade(args.juego, args.pantalla_completa).run()


if __name__ == "__main__":
    main()
