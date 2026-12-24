"""Platformer state and physics shared by the desktop and Android games."""

from dataclasses import dataclass
from math import sin


WIDTH, HEIGHT = 1000, 600
WORLD_WIDTH = 3400
FLOOR = 510
PLAYER_W, PLAYER_H = 34, 48
GRAVITY = 0.55
MOVE_SPEED = 4.4
JUMP_SPEED = -12.0
FPS = 60


LEVELS = (
    {
        "ground": ((0, 720), (820, 1590), (1700, 2480), (2600, 3400)),
        "platforms": (
            (390, 415, 150), (550, 365, 100), (935, 410, 145),
            (1150, 335, 130), (1400, 410, 120), (1700, 405, 145),
            (1970, 330, 130), (2140, 410, 110), (2650, 410, 135),
            (2860, 335, 130), (3060, 415, 120),
        ),
        "gifts": (
            (260, 475), (455, 380), (600, 330), (1000, 375),
            (1210, 300), (1460, 375), (1770, 370), (2030, 295),
            (2190, 375), (2710, 375), (2920, 300), (3120, 380),
        ),
        "enemies": (
            (560, 535, 675), (1250, 1100, 1360), (1910, 1880, 1930),
            (2330, 2300, 2430), (2800, 2785, 3020),
        ),
        "enemy_speed": 1.15,
        "enemy_types": ("snowman",),
        "background": ("#1c3554", "#ffeabb", "#1c3554", "#304963", "#829ba7", "#2c5360"),
        "scene": "moonlit_forest",
    },
    {
        "ground": ((0, 650), (760, 1400), (1510, 2200), (2310, 3400)),
        "platforms": ((340, 420, 130), (500, 365, 110), (900, 410, 130),
                      (1120, 350, 120), (1310, 405, 90), (1630, 410, 130),
                      (1840, 350, 120), (2050, 405, 100), (2440, 410, 130),
                      (2670, 350, 120), (2910, 405, 100), (3150, 390, 120)),
        "gifts": ((250, 475), (405, 385), (545, 330), (960, 375),
                  (1160, 315), (1350, 370), (1690, 375), (1880, 315),
                  (2100, 370), (2510, 375), (2720, 315), (2960, 370),
                  (3200, 355)),
        "enemies": ((560, 510, 625), (1030, 930, 1100), (1330, 1290, 1370),
                    (1770, 1660, 1820), (2140, 2070, 2180), (2510, 2360, 2580)),
        "enemy_speed": 1.2,
        "enemy_types": ("snowman", "gingerbread"),
        "background": ("#101d42", "#d9ffd9", "#101d42", "#263c67", "#83a8bd", "#24485a"),
        "scene": "aurora",
    },
    {
        "ground": ((0, 620), (740, 1330), (1450, 2080), (2200, 2780), (2890, 3400)),
        "platforms": ((300, 410, 130), (470, 350, 120), (830, 410, 125),
                      (1010, 350, 110), (1200, 400, 100), (1550, 410, 120),
                      (1730, 350, 110), (1930, 405, 100), (2290, 410, 125),
                      (2470, 345, 110), (2650, 400, 100), (2980, 410, 120),
                      (3160, 350, 120)),
        "gifts": ((220, 475), (355, 375), (515, 315), (880, 375),
                  (1065, 315), (1240, 365), (1590, 375), (1785, 315),
                  (1970, 370), (2330, 375), (2520, 310), (2690, 365),
                  (3020, 375), (3210, 315)),
        "enemies": ((500, 440, 590), (930, 850, 1060), (1250, 1200, 1300),
                    (1630, 1550, 1710), (1860, 1800, 2020), (2380, 2260, 2480),
                    (2670, 2600, 2740)),
        "enemy_speed": 1.25,
        "enemy_types": ("snowman", "gingerbread", "penguin"),
        "background": ("#0d3445", "#e2f5ff", "#0d3445", "#1b5367", "#91c5cf", "#26616b"),
        "scene": "ice_caves",
    },
    {
        "ground": ((0, 600), (730, 1270), (1400, 1940), (2070, 2610), (2740, 3400)),
        "platforms": ((280, 415, 115), (440, 355, 110), (810, 410, 110),
                      (980, 350, 105), (1150, 405, 100), (1480, 410, 110),
                      (1650, 350, 105), (1830, 405, 95), (2140, 410, 110),
                      (2310, 350, 105), (2480, 405, 95), (2810, 410, 110),
                      (2990, 350, 105), (3190, 405, 110)),
        "gifts": ((200, 475), (335, 380), (485, 320), (850, 375),
                  (1025, 315), (1195, 370), (1520, 375), (1695, 315),
                  (1870, 370), (2180, 375), (2355, 315), (2520, 370),
                  (2850, 375), (3035, 315), (3240, 370)),
        "enemies": ((480, 440, 565), (880, 800, 990), (1180, 1130, 1240),
                    (1550, 1480, 1620), (1880, 1820, 1910), (2220, 2140, 2300),
                    (2540, 2480, 2580), (2940, 2840, 3040)),
        "enemy_speed": 1.3,
        "enemy_types": ("snowman", "gingerbread", "penguin"),
        "background": ("#42233c", "#ffe8b5", "#42233c", "#713a52", "#d18b83", "#703e55"),
        "scene": "candy_village",
    },
    {
        "ground": ((0, 590), (730, 1260), (1400, 1930), (2070, 2600), (2740, 3400)),
        "platforms": ((260, 410, 110), (420, 350, 100), (800, 405, 100),
                      (960, 345, 100), (1130, 400, 95), (1470, 405, 100),
                      (1630, 345, 100), (1810, 400, 95), (2140, 405, 100),
                      (2300, 345, 100), (2470, 400, 95), (2810, 405, 100),
                      (2970, 345, 100), (3160, 400, 105)),
        "gifts": ((190, 475), (310, 375), (465, 315), (840, 370),
                  (1005, 310), (1170, 365), (1510, 370), (1675, 310),
                  (1850, 365), (2180, 370), (2345, 310), (2510, 365),
                  (2850, 370), (3015, 310), (3220, 365)),
        "enemies": ((470, 430, 550), (850, 790, 960), (1180, 1130, 1230),
                    (1520, 1460, 1600), (1870, 1810, 1910), (2210, 2130, 2290),
                    (2540, 2480, 2580), (2890, 2800, 2990), (3220, 3150, 3320)),
        "enemy_speed": 1.35,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer"),
        "background": ("#123445", "#d9f9ff", "#123445", "#28677a", "#9edce0", "#347887"),
        "scene": "frozen_lake",
    },
    {
        "ground": ((0, 580), (730, 1250), (1400, 1920), (2070, 2590), (2740, 3400)),
        "platforms": ((250, 410, 100), (400, 350, 95), (790, 405, 95),
                      (945, 345, 95), (1110, 400, 90), (1460, 405, 95),
                      (1615, 345, 95), (1780, 400, 90), (2130, 405, 95),
                      (2285, 345, 95), (2450, 400, 90), (2800, 405, 95),
                      (2960, 345, 95), (3140, 400, 100)),
        "gifts": ((180, 475), (295, 375), (445, 315), (825, 370),
                  (985, 310), (1150, 365), (1490, 370), (1655, 310),
                  (1820, 365), (2160, 370), (2325, 310), (2490, 365),
                  (2830, 370), (2995, 310), (3200, 365)),
        "enemies": ((460, 425, 540), (850, 780, 960), (1170, 1110, 1220),
                    (1510, 1450, 1600), (1850, 1790, 1900), (2200, 2120, 2290),
                    (2520, 2460, 2570), (2880, 2790, 2990), (3200, 3130, 3320),
                    (2390, 2340, 2500)),
        "enemy_speed": 1.4,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer", "rabbit"),
        "background": ("#351d4c", "#ffe6c8", "#351d4c", "#593768", "#b39ac7", "#4c3b64"),
        "scene": "frosted_forest",
    },
    {
        "ground": ((0, 570), (730, 1240), (1400, 1910), (2070, 2580), (2740, 3400)),
        "platforms": ((240, 405, 95), (390, 345, 90), (780, 400, 90),
                      (930, 340, 90), (1090, 395, 85), (1450, 400, 90),
                      (1600, 340, 90), (1760, 395, 85), (2120, 400, 90),
                      (2270, 340, 90), (2430, 395, 85), (2790, 400, 90),
                      (2940, 340, 90), (3120, 395, 95)),
        "gifts": ((170, 475), (285, 370), (435, 310), (815, 365),
                  (970, 305), (1130, 360), (1480, 365), (1640, 305),
                  (1800, 360), (2150, 365), (2310, 305), (2470, 360),
                  (2820, 365), (2980, 305), (3190, 360)),
        "enemies": ((450, 420, 530), (840, 770, 950), (1160, 1100, 1210),
                    (1500, 1440, 1590), (1840, 1780, 1890), (2190, 2110, 2280),
                    (2510, 2450, 2560), (2870, 2780, 2980), (3190, 3120, 3320),
                    (2350, 2300, 2470), (1570, 1500, 1650)),
        "enemy_speed": 1.45,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer", "rabbit"),
        "background": ("#152f4b", "#fff0ce", "#152f4b", "#315a79", "#a9c5d5", "#3c7184"),
        "scene": "starfall",
    },
    {
        "ground": ((0, 560), (730, 1230), (1400, 1900), (2070, 2570), (2740, 3400)),
        "platforms": ((230, 400, 90), (375, 340, 85), (770, 395, 85),
                      (915, 335, 85), (1070, 390, 80), (1440, 395, 85),
                      (1585, 335, 85), (1740, 390, 80), (2110, 395, 85),
                      (2255, 335, 85), (2410, 390, 80), (2780, 395, 85),
                      (2930, 335, 85), (3100, 390, 90)),
        "gifts": ((160, 475), (270, 365), (425, 305), (805, 360),
                  (955, 300), (1110, 355), (1470, 360), (1625, 300),
                  (1780, 355), (2140, 360), (2295, 300), (2450, 355),
                  (2810, 360), (2965, 300), (3170, 355)),
        "enemies": ((440, 415, 520), (830, 760, 940), (1150, 1090, 1200),
                    (1490, 1430, 1580), (1830, 1770, 1880), (2180, 2100, 2270),
                    (2500, 2440, 2550), (2860, 2770, 2970), (3180, 3110, 3310),
                    (2340, 2290, 2460), (1560, 1490, 1640), (2860, 2800, 2930)),
        "enemy_speed": 1.5,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer", "rabbit"),
        "background": ("#482b35", "#fff0c7", "#482b35", "#814a4b", "#d99b82", "#80505a"),
        "scene": "gingerbread_town",
    },
    {
        "ground": ((0, 550), (730, 1220), (1400, 1890), (2070, 2560), (2740, 3400)),
        "platforms": ((220, 395, 85), (360, 335, 80), (760, 390, 80),
                      (900, 330, 80), (1050, 385, 75), (1430, 390, 80),
                      (1570, 330, 80), (1720, 385, 75), (2100, 390, 80),
                      (2240, 330, 80), (2390, 385, 75), (2770, 390, 80),
                      (2920, 330, 80), (3080, 385, 85)),
        "gifts": ((150, 475), (255, 360), (410, 300), (795, 355),
                  (940, 295), (1090, 350), (1460, 355), (1610, 295),
                  (1760, 350), (2130, 355), (2280, 295), (2430, 350),
                  (2800, 355), (2955, 295), (3150, 350)),
        "enemies": ((430, 410, 510), (820, 750, 930), (1140, 1080, 1190),
                    (1480, 1420, 1570), (1820, 1760, 1870), (2170, 2090, 2260),
                    (2490, 2430, 2540), (2850, 2760, 2960), (3170, 3100, 3300),
                    (2330, 2280, 2450), (1550, 1480, 1630), (2850, 2790, 2920),
                    (1800, 1770, 1870)),
        "enemy_speed": 1.55,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer", "rabbit"),
        "background": ("#102d48", "#ffe7b8", "#102d48", "#28516b", "#a2c2d1", "#356679"),
        "scene": "north_pole",
    },
    {
        "ground": ((0, 550), (730, 1220), (1400, 1890), (2070, 2560), (2740, 3400)),
        "platforms": ((210, 395, 80), (345, 335, 75), (755, 390, 75),
                      (890, 330, 75), (1040, 385, 70), (1425, 390, 75),
                      (1560, 330, 75), (1710, 385, 70), (2095, 390, 75),
                      (2230, 330, 75), (2380, 385, 70), (2765, 390, 75),
                      (2905, 330, 75), (3070, 385, 80)),
        "gifts": ((145, 475), (245, 360), (400, 300), (790, 355),
                  (930, 295), (1080, 350), (1455, 355), (1595, 295),
                  (1745, 350), (2125, 355), (2265, 295), (2415, 350),
                  (2795, 355), (2945, 295), (3140, 350)),
        "enemies": ((425, 405, 510), (815, 745, 930), (1135, 1075, 1190),
                    (1475, 1415, 1570), (1815, 1755, 1870), (2165, 2085, 2260),
                    (2485, 2425, 2540), (2845, 2755, 2960), (3165, 3095, 3300),
                    (2325, 2275, 2450), (1545, 1475, 1630), (2845, 2785, 2920),
                    (1795, 1765, 1870), (1080, 1030, 1170)),
        "enemy_speed": 1.6,
        "enemy_types": ("snowman", "gingerbread", "penguin", "reindeer", "rabbit"),
        "background": ("#28183f", "#e5fff2", "#28183f", "#49376d", "#b5bad7", "#4a577c"),
        "scene": "aurora_summit",
    },
)


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    def overlaps(self, other):
        return (self.x < other.x + other.w and self.x + self.w > other.x
                and self.y < other.y + other.h and self.y + self.h > other.y)


@dataclass
class Enemy:
    x: float
    left: float
    right: float
    direction: int = 1
    alive: bool = True
    speed: float = 1.15
    kind: str = "snowman"
    animation_tick: int = 0
    jump_y: float = 0.0
    jump_vy: float = 0.0

    @property
    def waddle_x(self):
        return 2.5 * sin(self.animation_tick * 0.25) if self.kind == "penguin" else 0

    @property
    def waddle_y(self):
        return abs(sin(self.animation_tick * 0.25)) * 1.5 if self.kind == "penguin" else 0

    @property
    def box(self):
        return Box(self.x, FLOOR - 34 + self.jump_y, 36, 34)


class World:
    def __init__(self):
        self.level = 1
        self.platforms = []
        self.gifts = []
        self.enemies = []
        self.player = Box(80, FLOOR - PLAYER_H, PLAYER_W, PLAYER_H)
        self.vx = 0.0
        self.vy = 0.0
        self.grounded = True
        self.lives = 3
        self.invulnerable = 0
        self.score = 0
        self.total_gifts = sum(len(level["gifts"]) for level in LEVELS)
        self.state = "title"
        self.facing = 1
        self.ticks = 0
        self._load_level(self.level)

    def _load_level(self, level):
        layout = LEVELS[level - 1]
        self.level = level
        self.background = layout["background"]
        self.scene = layout["scene"]
        self.platforms = [
            Box(start, FLOOR, end - start, 90)
            for start, end in layout["ground"]
        ]
        self.platforms.extend(Box(x, y, width, 20) for x, y, width in layout["platforms"])
        self.gifts = [[x, y, False] for x, y in layout["gifts"]]
        enemy_types = layout["enemy_types"]
        self.enemies = [
            Enemy(
                x, left, right, speed=layout["enemy_speed"],
                kind=enemy_types[index % len(enemy_types)],
                animation_tick=int(x) % 120,
            )
            for index, (x, left, right) in enumerate(layout["enemies"])
        ]
        self.player.x, self.player.y = 80, FLOOR - PLAYER_H
        self.vx = self.vy = 0
        self.grounded = True
        self.invulnerable = 0
        self.facing = 1

    def hurt(self):
        if self.invulnerable:
            return
        self.lives -= 1
        if self.lives <= 0:
            self.state = "gameover"
            return
        self.player.x, self.player.y = 80, FLOOR - PLAYER_H
        self.vx = self.vy = 0
        self.grounded = True
        self.invulnerable = 90

    def update(self, left=False, right=False, jump=False):
        if self.state != "playing":
            return
        self.ticks += 1
        if self.invulnerable:
            self.invulnerable -= 1
        self.vx = (int(right) - int(left)) * MOVE_SPEED
        if self.vx:
            self.facing = 1 if self.vx > 0 else -1
        if jump and self.grounded:
            self.vy = JUMP_SPEED
            self.grounded = False

        self.player.x += self.vx
        self.player.x = max(0, min(WORLD_WIDTH - PLAYER_W, self.player.x))
        for platform in self.platforms:
            if self.player.overlaps(platform):
                if self.vx > 0:
                    self.player.x = platform.x - PLAYER_W
                elif self.vx < 0:
                    self.player.x = platform.x + platform.w

        previous_bottom = self.player.y + PLAYER_H
        self.vy = min(self.vy + GRAVITY, 14)
        self.player.y += self.vy
        self.grounded = False
        for platform in self.platforms:
            if self.player.overlaps(platform):
                if self.vy > 0:
                    self.player.y = platform.y - PLAYER_H
                    self.grounded = True
                elif self.vy < 0:
                    self.player.y = platform.y + platform.h
                self.vy = 0

        for gift in self.gifts:
            if not gift[2] and self.player.overlaps(Box(gift[0] - 12, gift[1] - 12, 24, 24)):
                gift[2] = True
                self.score += 1

        for enemy in self.enemies:
            if not enemy.alive:
                continue
            enemy.animation_tick += 1
            if enemy.kind == "rabbit":
                if enemy.jump_y == 0 and enemy.animation_tick % 105 == 0:
                    enemy.jump_vy = -5.5
                if enemy.jump_vy or enemy.jump_y:
                    enemy.jump_vy += 0.35
                    enemy.jump_y += enemy.jump_vy
                    if enemy.jump_y >= 0:
                        enemy.jump_y = 0
                        enemy.jump_vy = 0
            enemy.x += enemy.direction * enemy.speed
            if enemy.x <= enemy.left or enemy.x >= enemy.right:
                enemy.x = max(enemy.left, min(enemy.right, enemy.x))
                enemy.direction *= -1
            if self.player.overlaps(enemy.box):
                if self.vy > 0 and previous_bottom <= enemy.box.y + 8:
                    enemy.alive = False
                    self.player.y = enemy.box.y - PLAYER_H
                    self.vy = -8.5
                else:
                    self.hurt()
                    break

        if self.player.y > HEIGHT + 80:
            self.hurt()
        if self.player.x >= WORLD_WIDTH - 100 and self.player.y + PLAYER_H <= FLOOR + 1:
            if self.level == len(LEVELS):
                self.state = "won"
            else:
                self._load_level(self.level + 1)
