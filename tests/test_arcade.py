"""Pruebas reproducibles sin pantalla ni altavoces reales."""

import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame as pg

from juegos.red import rotate
from main import GAMES, Arcade, load_records, save_records
from motor import AREA, H, W


class Keys:
    def __init__(self, *keys):
        self.keys = set(keys)

    def __getitem__(self, k):
        return k in self.keys


class TestArcade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.s = pg.display.set_mode((W, H))

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def test_ten_games_draw_and_update(self):
        self.assertEqual(len(GAMES), 10)
        for name, cls in GAMES.items():
            with self.subTest(game=name):
                game = cls()
                for frame in range(180):
                    game.tick(1 / 60, Keys(), AREA.center)
                    if frame % 30 == 0:
                        game.draw(self.s)
                game.draw(self.s)

    def test_movement(self):
        g = GAMES["orbita"]()
        x = g.p.x
        g.tick(0.1, Keys(pg.K_d), AREA.center)
        self.assertGreater(g.p.x, x)

    def test_memory_solved(self):
        g = GAMES["archivo"]()
        for value in range(10):
            for i, v in enumerate(g.values):
                if v == value:
                    g.event(
                        pg.event.Event(
                            pg.MOUSEBUTTONDOWN, button=1, pos=g.cards[i].center
                        )
                    )
        g.tick(0.016, Keys(), AREA.center)
        self.assertTrue(g.won)

    def test_network_connected(self):
        g = GAMES["red"]()
        g.board = [r[:] for r in g.solution]
        g.powered = g.flood()
        self.assertEqual(len(g.powered), 36)
        g.tick(0.016, Keys(), AREA.center)
        self.assertTrue(g.won)
        self.assertEqual(rotate(3, 4), 3)

    def test_rhythm_perfect(self):
        g = GAMES["pulso"]()
        for time, lane, _ in g.notes:
            g.elapsed = time
            g.event(
                pg.event.Event(pg.KEYDOWN, key=[pg.K_d, pg.K_f, pg.K_j, pg.K_k][lane])
            )
        g.tick(0.01, Keys(), AREA.center)
        self.assertTrue(g.won)
        self.assertEqual(g.hit, 48)

    def test_maze_solvable(self):
        from collections import deque

        g = GAMES["laberinto"]()
        seen = {g.player}
        q = deque([g.player])
        while q:
            x, y = q.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                p = (x + dx, y + dy)
                if p not in seen and g.maze[p[1]][p[0]] == 0:
                    seen.add(p)
                    q.append(p)
        self.assertIn(g.exit, seen)
        self.assertTrue(g.signals <= seen)

    def test_orbita_rescue(self):
        g = GAMES["orbita"]()
        g.saved = 11
        g.gems = [g.p.copy()]
        g.tick(1 / 60, Keys(), AREA.center)
        self.assertTrue(g.won)

    def test_marea_objective(self):
        g = GAMES["marea"]()
        g.items = [[g.p.copy(), False]]
        g.collected = 17
        g.tick(1 / 60, Keys(), AREA.center)
        self.assertTrue(g.won)

    def test_ruta_finish(self):
        g = GAMES["ruta"]()
        g.dist = 1999
        g.tick(0.1, Keys(), AREA.center)
        self.assertTrue(g.won)

    def test_cumbre_all_jumps(self):
        g = GAMES["cumbre"]()
        for idx, platform in enumerate(g.platforms[1:], 1):
            g.event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
            for _ in range(120):
                dx = platform.centerx - g.p.x
                keys = Keys(pg.K_d) if dx > 4 else Keys(pg.K_a) if dx < -4 else Keys()
                g.tick(1 / 60, keys, AREA.center)
                if g.on and g.checkpoint == idx:
                    break
            self.assertEqual(g.checkpoint, idx)
        self.assertTrue(g.won)

    def test_prisma_collision(self):
        from motor import V

        g = GAMES["prisma"]()
        g.launched = True
        block = g.blocks[-1]
        g.blocks = [block]
        g.ball = V(block[0].centerx, block[0].bottom + 13)
        g.vel = V(0, -320)
        g.tick(0.05, Keys(), g.paddle.center)
        self.assertTrue(g.won)

    def test_jardin_five_waves(self):
        g = GAMES["jardin"]()
        for k in [(3, 2), (6, 3), (10, 4)]:
            g.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=g.center(*k)))
        for wave in range(5):
            for k in [(5, 0), (7, 5), (11, 3), (12, 1), (4, 3), (9, 3)]:
                if g.credits >= 40 and k not in g.towers:
                    g.event(
                        pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=g.center(*k))
                    )
            for k in g.towers:
                if g.credits >= 35:
                    g.event(
                        pg.event.Event(pg.MOUSEBUTTONDOWN, button=3, pos=g.center(*k))
                    )
            g.start()
            for _ in range(10000):
                g.tick(1 / 60, Keys(), AREA.center)
                if not g.active or g.finished:
                    break
            self.assertFalse(g.active)
        self.assertTrue(g.won)

    def test_records(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "records.json"
            self.assertEqual(load_records(p), {})
            self.assertTrue(save_records({"orbita": 123}, p))
            self.assertEqual(load_records(p), {"orbita": 123})

    def test_menu_navigation(self):
        a = Arcade()
        a.draw()
        a.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
        self.assertEqual(a.mode, "intro")
        a.draw()
        a.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
        self.assertEqual(a.mode, "play")
        a.event(pg.event.Event(pg.KEYDOWN, key=pg.K_p))
        self.assertEqual(a.mode, "pause")
        a.draw()
        a.event(pg.event.Event(pg.KEYDOWN, key=pg.K_p))
        self.assertEqual(a.mode, "play")
        a.event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
        self.assertEqual(a.mode, "menu")


if __name__ == "__main__":
    unittest.main()
