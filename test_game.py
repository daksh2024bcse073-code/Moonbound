import tempfile
import unittest
from pathlib import Path
import pygame as pg
from game import Game, Ghost, Zombie, Sprinter, W, H, FLOOR


class Tests(unittest.TestCase):
    def test_round(self):
        pg.font.init()
        screen = pg.Surface((W, H))
        with tempfile.TemporaryDirectory() as folder:
            game = Game(Path(folder) / "record")
            game.key(pg.K_RIGHT)
            self.assertEqual(game.choice, 1)
            game.draw(screen)
            game.key(pg.K_RETURN)
            game.key(pg.K_p)
            game.update(.02)
            self.assertEqual(game.distance, 0)
            game.key(pg.K_p)
            for _ in range(3):
                game.key(pg.K_SPACE)
                game.update(.02, 1)
            self.assertEqual(game.player.jumps, 2)
            self.assertLess(game.player.y, FLOOR)
            self.assertGreater(game.player.x, 90)
            for _ in range(300):
                game.update(1/60)
            game.draw(screen)
            self.assertEqual(game.scene, "over")
            self.assertGreater(game.score, 0)
            self.assertEqual(Game(game.save).best, game.score)
            game.key(pg.K_r)
            self.assertEqual((game.score, game.scene), (0, "run"))
            game.key(pg.K_ESCAPE)
            self.assertEqual(game.scene, "menu")

    def test_dodge(self):
        for kind in (Ghost, Zombie, Sprinter):
            game = Game()
            game.start()
            enemy = kind()
            game.enemies = [enemy]
            enemy.x = 150
            if kind != Ghost:
                game.key(pg.K_SPACE)
            for _ in range(60):
                game.update(1/60)
            self.assertEqual(game.scene, "run")
            self.assertLess(enemy.x, game.player.x)

    def test_bat_and_dive(self):
        from game import Bat
        with tempfile.TemporaryDirectory() as folder:
            g = Game(Path(folder)/"record")
            for duck in (True, False):
                g.start()
                g.delay = 5
                bat = Bat()
                bat.x = 165
                g.enemies = [bat]
                g.player.jump()
                for _ in range(36):
                    g.update(1/60, duck=True)
                    if g.player.y == FLOOR:
                        break
                self.assertEqual(g.player.y, FLOOR)
                for _ in range(40):
                    g.update(1/60, duck=duck)
                self.assertEqual(g.scene, "run" if duck else "over")

    def test_course(self):
        import random
        from game import Bat
        pg.font.init()
        random.seed(42)
        with tempfile.TemporaryDirectory() as folder:
            g = Game(Path(folder)/"record")
            g.start()
            for frame in range(3600):
                duck = False
                for e in g.enemies:
                    dx = e.x-g.player.x
                    if isinstance(e, Bat):
                        duck |= -25 < dx < 75
                    elif not isinstance(e, Ghost):
                        pace = min(300, 175 + g.distance/80)
                        if 0 < dx < pace*e.speed*.33 and not g.player.jumps:
                            g.player.jump()
                g.update(1/60, duck=duck)
                if frame % 60 == 0:
                    g.draw(pg.Surface((W,H)))
                self.assertEqual(g.scene, "run", frame)
            self.assertEqual(g.level, 6)
            self.assertGreater(g.points, 100)
            g.start()
            self.assertEqual((g.points, g.chain, g.stars), (0, 0, []))

    def test_help_freezes_and_returns(self):
        pg.font.init()
        game = Game()
        for scene in ("menu", "run", "pause", "over"):
            game.start()
            game.scene = scene
            game.key(pg.K_h)
            self.assertEqual(game.scene, "help")
            game.update(1)
            game.draw(pg.Surface((W,H)))
            self.assertEqual(game.distance, 0)
            game.key(pg.K_ESCAPE)
            self.assertEqual(game.scene, scene)
