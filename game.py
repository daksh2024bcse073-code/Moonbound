"""Moonbound — a moonlit endless runner."""
import math
import random
from pathlib import Path

import pygame as pg

W, H, FLOOR = 480, 270, 222
INK, WHITE, GOLD, MINT = "#100f28", "#fff5df", "#ffce69", "#64f4ca"
HEROES = [("EMBER", "#ff7356"), ("FROST", "#54dcef")]
SAVE = Path.home() / ".moonbound-best"


def label(surface, message, x, y, size=16, color=WHITE):
    font = pg.font.Font(None, size)
    for offset, tint in [(2, INK), (0, color)]:
        img = font.render(message, False, tint)
        surface.blit(img, img.get_rect(center=(x, y + offset)))


class Night:
    def __init__(self):
        rng = random.Random(84)
        self.sky = pg.Surface((W, H))
        for y in range(H):
            shade = pg.Color("#111337").lerp("#b05a93", min(1, y / FLOOR) ** 2)
            pg.draw.line(self.sky, shade, (0, y), (W, y))
        for _ in range(132):
            x, y = rng.randrange(W), rng.randrange(165)
            self.sky.set_at((x, y), WHITE)
            if rng.random() < .1:
                pg.draw.line(self.sky, WHITE, (x-1, y), (x+1, y))
                pg.draw.line(self.sky, WHITE, (x, y-2), (x, y+2))
        for radius, color in [(46, "#513769"), (39, "#895476"), (33, GOLD), (31, WHITE)]:
            pg.draw.circle(self.sky, color, (394, 73), radius)
        for x, y, r in [(379, 62, 6), (388, 55, 3), (405, 86, 8), (393, 92, 3)]:
            pg.draw.circle(self.sky, "#ffe2aa", (x, y), r)
        # Broken cloud banks and a distant castle against the moon.
        for _ in range(24):
            x, y = rng.randrange(W), rng.randrange(75, 140)
            self.sky.fill("#955689", (x, y, rng.randrange(15, 72), 2))
        for x, peak in [(300,83), (323,63), (347,92), (367,105)]:
            self.sky.fill("#422f62", (x-9,peak+20,19,110))
            pg.draw.polygon(self.sky, "#352852", [(x-12,peak+21),(x,peak),(x+12,peak+21)])
            self.sky.fill("#302547", (x,peak-10,1,14))
            self.sky.fill("#fd8e88", (x+1,peak-10,9,4))
            for row in range(3):
                for col in (-5, 2):
                    self.sky.fill(GOLD, (x+col,peak+26+12*row,3,5))
        self.layers = []
        for i, color in enumerate(["#543868", "#312654", "#191936"]):
            layer = pg.Surface((W, H), pg.SRCALPHA)
            for x in range(0, W, 12):
                top = rng.randint(120, 161) + i * 21 + int(10*math.sin(x/32))
                for cx in (x, x-W, x+W):
                    pg.draw.rect(layer, color, (cx-2, top+20, 4, FLOOR-top))
                    for j in range(4):
                        a, b = 8+j*4, top+j*14
                        pg.draw.polygon(layer, color, [(cx, b), (cx-a, b+32), (cx+a, b+32)])
            for _ in range(22):
                layer.fill("#daa273", (rng.randrange(W),rng.randrange(163,214),1,2))
            self.layers.append(layer)

    def draw(self, s, distance):
        s.blit(self.sky, (0, 0))
        for layer, speed in zip(self.layers, (.06, .16, .36)):
            x = -int(distance * speed) % W
            s.blit(layer, (x-W, 0))
            s.blit(layer, (x, 0))
        for i in range(15):
            x = int(i*79 - distance*.44) % W
            y = int(163 + 35*math.sin(i*7+distance*.003))
            pg.draw.circle(s, "#705477", (x,y), 2)
            s.fill(GOLD, (x-1,y-1,2,2))
        s.fill(INK, (0, FLOOR, W, H-FLOOR))
        for x in range(-int(distance) % 24 - 24, W, 24):
            for offset, height in [(3,4),(6,7),(9,3),(19,2)]:
                s.fill("#328a89", (x+offset,FLOOR-height,2,height))
            s.fill("#42335a", (x, FLOOR+4, 23, 11))
            s.fill("#292142", (x+7, FLOOR+16, 23, 10))
            s.fill("#218585", (x, FLOOR, 24, 6))
            s.fill(MINT, (x, FLOOR, 24, 2))
            s.fill("#218585", (x+4, FLOOR+5, 4, 4))


def sprite(s, x, y, kind, color, tick, scale=2):
    """Draw a sprite anchored at its feet."""
    step = int(tick * 9) % 2
    def box(a, b, w, h, tint):
        s.fill(tint, (int(x)+a*scale, int(y)+(b-16)*scale, w*scale, h*scale))

    if kind == "bat":
        for side in (-1, 1):
            for i in range(4):
                box(side*(4+i*2)-1, 9+i*(1 if step else -1), 2, 5-i, color)
        box(-4, 8, 8, 7, color)
        for ear in (-4, 2):
            box(ear, 6, 2, 3, color)
            box(ear, 10, 2, 2, GOLD)
        return
    if kind == "ghost":
        box(-4, 2, 8, 2, color)
        box(-6, 4, 12, 10, color)
        for i in (-6, -2, 2):
            box(i+step, 14, 3, 2, color)
        for i in (-4, 0):
            box(i, 6, 2, 4, INK)
        box(-2, 11, 2, 1, INK)
        return
    for i in (-4, 1):
        box(i, 12, 3, 4 if (i < 0) == step else 2, "#8276bc")
    box(-4, 8, 8, 5, color)
    box(-5, 1, 10, 8, color)
    if kind == "hero":
        box(-4, 0, 8, 2, color)
        box(-3, 3, 8, 5, INK)
        box(0, 4, 1, 3, WHITE)
        box(3, 4, 1, 3, WHITE)
        box(-5, 8, 9, 2, GOLD)
        box(-11, 7+step, 6, 2, GOLD)
        box(-10, 9+step, 3, 1, "#df6850")
        box(-4, 1, 7, 1, pg.Color(color).lerp(WHITE,.55))
        box(-5, 3, 2, 5, pg.Color(color).lerp(INK,.35))
        box(-4, 10, 3, 3, pg.Color(color).lerp(INK,.4))
        box(-2, 8, 2, 2, WHITE)
        if color == HEROES[1][1]:
            box(-4, -2, 2, 3, color)
            box(2, -2, 2, 3, color)
        else:
            box(-2, -2, 3, 3, "#ff9d48")
            box(-3, -3, 2, 2, GOLD)
        box(2, 11, 3, 2, WHITE)
    else:
        box(-5, 1, 10, 2, "#342042")
        box(-4, 4, 2, 2, INK)
        box(0, 4, 2, 2, INK)
        box(-4, 7, 4, 1, WHITE)
        box(-9, 9+step, 8, 2, color)


class Player:
    def __init__(self):
        self.x, self.y = 90., float(FLOOR)
        self.vy = self.jumps = 0
        self.duck = False

    def jump(self):
        if self.jumps < 2:
            self.vy = -365
            self.jumps += 1

    def update(self, dt, direction):
        self.x = max(24, min(250, self.x + direction * dt * 165))
        self.vy += 920 * dt
        self.y += self.vy * dt
        if self.y >= FLOOR:
            self.y, self.vy, self.jumps = FLOOR, 0, 0

    @property
    def hitbox(self):
        if self.duck:
            return pg.Rect(self.x-8, self.y-14, 16, 14)
        return pg.Rect(self.x-8, self.y-29, 16, 28)


class Zombie:
    color, speed, kind = "#97e568", 1., "zombie"

    def __init__(self):
        self.x, self.y = W+18, FLOOR

    def update(self, dt, pace, tick):
        self.x -= pace * dt * self.speed

    @property
    def hitbox(self):
        return pg.Rect(self.x-9, self.y-27, 18, 26)


class Sprinter(Zombie):
    color, speed = "#ff5474", 1.38


class Ghost(Zombie):
    color, kind = "#caedff", "ghost"

    def update(self, dt, pace, tick):
        super().update(dt, pace, tick)
        self.y = FLOOR - 53 + 7 * math.sin(tick * 4)


class Bat(Zombie):
    color, kind = "#ed72fa", "bat"

    def __init__(self):
        super().__init__()
        self.y = FLOOR - 19

    @property
    def hitbox(self):
        return pg.Rect(self.x-10, self.y-16, 20, 15)


class Star:
    def __init__(self, enemy):
        self.enemy = enemy
        self.height = 9 if isinstance(enemy, (Ghost, Bat)) else 83

    @property
    def rect(self):
        return pg.Rect(self.enemy.x-6, FLOOR-self.height-6, 12, 12)

    def draw(self, s):
        x, y = self.rect.center
        pg.draw.polygon(s, GOLD, [(x,y-8),(x+3,y-2),(x+7,y),(x+3,y+2),
                                  (x,y+8),(x-3,y+2),(x-7,y),(x-3,y-2)])
        s.fill(WHITE, (x-1,y-2,3,4))


class Game:
    def __init__(self, save=SAVE):
        self.save = save
        try:
            self.best = int(save.read_text())
        except (OSError, ValueError):
            self.best = 0
        self.scene = "menu"
        self.choice = self.tick = self.distance = 0
        self.night = Night()

    def start(self):
        self.scene = "run"
        self.player = Player()
        self.enemies = []
        self.distance = self.score = 0
        self.delay = .35
        self.stars = []
        self.chain = self.longest = self.points = 0
        self.level = 1

    def key(self, key):
        if self.scene == "help":
            if key in (pg.K_h, pg.K_ESCAPE, pg.K_RETURN):
                self.scene = self.previous
            return
        if key == pg.K_h:
            self.previous, self.scene = self.scene, "help"
        elif key == pg.K_ESCAPE:
            self.scene = "menu"
        elif self.scene == "menu" and key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
            self.choice ^= 1
        elif self.scene in ("menu", "over") and key in (pg.K_RETURN, pg.K_SPACE, pg.K_r):
            self.start()
        elif key == pg.K_p and self.scene in ("run", "pause"):
            self.scene = "pause" if self.scene == "run" else "run"
        elif self.scene == "run" and key in (pg.K_SPACE, pg.K_UP, pg.K_w):
            self.player.jump()

    def spawn(self, pace):
        pool = [Zombie, Zombie, Sprinter, Ghost]
        if self.score >= 65:
            pool.extend([Bat, Bat])
        kind = Zombie if self.score < 25 else random.choice(pool)
        # Keep faster followers from catching the previous hazard near the player.
        for prev in self.enemies:
            gap = (W+18-24)/kind.speed - (prev.x-24)/prev.speed
            if gap < pace * 1.15:
                self.delay = .05
                return
        enemy = kind()
        self.enemies.append(enemy)
        self.stars.append(Star(enemy))
        if self.level >= 3 and kind is Zombie and random.random() < .45:
            partner = Zombie()
            partner.x += 47
            self.enemies.append(partner)
        self.delay = random.uniform(1.42, 1.85) - .07*(self.level-1)

    def update(self, dt, direction=0, duck=False):
        if self.scene in ("pause", "over", "help"):
            return
        self.tick += dt
        if self.scene == "menu":
            self.distance += 24 * dt
            return
        self.level = min(6, 1 + self.score // 100)
        pace = min(300, 175 + self.distance / 80)
        self.distance += pace * dt
        self.score = int(self.distance / 10)
        if duck and self.player.jumps:
            self.player.vy = max(470, self.player.vy)
        self.player.update(dt, direction)
        self.player.duck = duck and not self.player.jumps
        self.delay -= dt
        if self.delay <= 0:
            self.spawn(pace)
        for enemy in self.enemies:
            enemy.update(dt, pace, self.tick)
            if self.player.hitbox.colliderect(enemy.hitbox):
                self.scene = "over"
                if self.score > self.best:
                    self.best = self.score
                    try:
                        self.save.write_text(str(self.best))
                    except OSError:
                        pass
                break
        for star in self.stars.copy():
            if self.player.hitbox.colliderect(star.rect):
                self.chain += 1
                self.longest = max(self.longest, self.chain)
                self.points += 10 * min(5, self.chain)
                self.stars.remove(star)
            elif star.rect.right < 0:
                self.chain = 0
                self.stars.remove(star)
        self.enemies = [e for e in self.enemies if e.x > -20]

    def draw(self, s):
        self.night.draw(s, self.distance)
        if self.scene == "help":
            panel = pg.Rect(24, 8, 432, 254)
            pg.draw.rect(s, INK, panel, border_radius=9)
            pg.draw.rect(s, MINT, panel, 2, 9)
            label(s, "HOW TO PLAY", 240, 30, 26, GOLD)
            label(s, "Run as far as you can. One hit ends the run.", 240, 50, 16)
            for x, key, action in [(104,"A / D","Move"),(240,"SPACE","Jump twice"),(376,"S / DOWN","Duck or dive")]:
                pg.draw.rect(s, "#302854", (x-60,64,120,39), border_radius=5)
                label(s, key, x, 76, 16, MINT)
                label(s, action, x, 92, 16)
            for x, y, enemy, action in [(65,131,Zombie,"Jump over green zombies"),
                                       (267,131,Sprinter,"Jump over fast reds"),
                                       (65,171,Ghost,"Stay under ghosts"),
                                       (267,171,Bat,"Hold S under bats")]:
                sprite(s, x, y+14, enemy.kind, enemy.color, self.tick)
                label(s, action, x+98, y, 15)
            label(s, "Chain gold stars for up to 5x points. A miss resets the chain.", 240, 203, 15, GOLD)
            label(s, "P   Pause / resume       R   Retry after a hit       Esc   Menu", 240, 224, 15)
            label(s, "H  /  ESC    BACK", 240, 245, 17, MINT)
            return
        if self.scene == "menu":
            label(s, "MOONBOUND", 240, 46, 51, "#cc5260")
            label(s, "MOONBOUND", 240, 43, 51, GOLD)
            label(s, "CHOOSE YOUR RUNNER", 240, 83, 17)
            for i, (name, color) in enumerate(HEROES):
                x = 185 + i * 110
                rect = pg.Rect(x-45, 104, 90, 101)
                pg.draw.rect(s, "#30264b" if i == self.choice else INK, rect, border_radius=7)
                pg.draw.ellipse(s, INK, (x-24,166,48,8))
                if i == self.choice:
                    pg.draw.polygon(s, MINT, [(x-36,114),(x-26,114),(x-31,119)])
                pg.draw.rect(s, MINT if i == self.choice else "#655786", rect, 2, 7)
                sprite(s, x, 170, "hero", color, self.tick, 3)
                label(s, name, x, 188, 18, MINT if i == self.choice else WHITE)
            label(s, "A / D   SELECT         ENTER   RUN         H   HOW TO PLAY", 240, 254, 17, MINT)
            return
        pg.draw.rect(s, INK, (7,6,466,28), border_radius=6)
        s.fill("#463662", (16,31,448,2))
        s.fill(MINT, (16,31,448 if self.level == 6 else int(4.48*(self.score%100)),2))
        pg.draw.ellipse(s, INK, (self.player.x-14,FLOOR-4,28,5))
        label(s, f"{self.score:05} m", 53, 20, 21)
        label(s, f"BEST  {self.best} m", 420, 20, 17, GOLD)
        label(s, f"LV {self.level}    STARS {self.points}    x{max(1,min(5,self.chain))}", 240, 20, 16, GOLD)
        for star in self.stars:
            star.draw(s)
        color = HEROES[self.choice][1]
        if self.player.duck:
            pose = pg.Surface((46, 32), pg.SRCALPHA)
            sprite(pose, 23, 32, "hero", color, self.tick)
            s.blit(pg.transform.scale(pose, (46, 15)), (self.player.x-23, FLOOR-15))
        else:
            sprite(s, self.player.x, self.player.y, "hero", color, self.tick)
        for e in self.enemies:
            sprite(s, e.x, e.y, e.kind, e.color, self.tick)
            if isinstance(e, Bat) and e.x > self.player.x:
                label(s, "DUCK", min(456,e.x), FLOOR-56, 14, GOLD)
        label(s, "A/D MOVE    SPACE JUMP x2    S DUCK / DIVE    P PAUSE    H HELP", 240, 255, 14)
        if self.scene in ("over", "pause"):
            pg.draw.rect(s, INK, (105, 73, 270, 90), border_radius=8)
            over = self.scene == "over"
            label(s, "CAUGHT!" if over else "PAUSED", 240, 104, 34, GOLD)
            if over:
                label(s, f"{self.points} STAR POINTS    BEST STREAK {self.longest}", 240, 63, 17, GOLD)
            label(s, "R   RETRY      ESC   MENU" if over else "P   RESUME", 240, 137, 18)


def main():
    pg.init()
    window = pg.display.set_mode((W*2, H*2))
    pg.display.set_caption("Moonbound")
    canvas = pg.Surface((W, H))
    clock = pg.time.Clock()
    game = Game()
    while True:
        dt = min(clock.tick(60) / 1000, .04)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return
            if event.type == pg.KEYDOWN:
                game.key(event.key)
        keys = pg.key.get_pressed()
        game.update(dt, (keys[pg.K_RIGHT] or keys[pg.K_d]) - (keys[pg.K_LEFT] or keys[pg.K_a]), keys[pg.K_s] or keys[pg.K_DOWN])
        game.draw(canvas)
        pg.transform.scale(canvas, window.get_size(), window)
        pg.display.flip()


if __name__ == "__main__":
    main()
