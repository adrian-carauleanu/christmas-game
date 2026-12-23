"""Platformer state and physics shared by the desktop and Android games."""

from dataclasses import dataclass


WIDTH, HEIGHT = 1000, 600
WORLD_WIDTH = 3400
FLOOR = 510
PLAYER_W, PLAYER_H = 34, 48
GRAVITY = 0.55
MOVE_SPEED = 4.4
JUMP_SPEED = -12.0
FPS = 60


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

    @property
    def box(self):
        return Box(self.x, FLOOR - 34, 36, 34)


class World:
    def __init__(self):
        self.platforms = [
            Box(0, FLOOR, 720, 90), Box(820, FLOOR, 770, 90),
            Box(1700, FLOOR, 780, 90), Box(2600, FLOOR, 800, 90),
            Box(390, 415, 150, 20), Box(550, 365, 100, 20),
            Box(935, 410, 145, 20), Box(1150, 335, 130, 20),
            Box(1400, 410, 120, 20), Box(1700, 405, 145, 20),
            Box(1970, 330, 130, 20), Box(2140, 410, 110, 20),
            Box(2650, 410, 135, 20), Box(2860, 335, 130, 20),
            Box(3060, 415, 120, 20),
        ]
        self.gifts = [
            [260, 475, False], [455, 380, False], [600, 330, False],
            [1000, 375, False], [1210, 300, False], [1460, 375, False],
            [1770, 370, False], [2030, 295, False], [2190, 375, False],
            [2710, 375, False], [2920, 300, False], [3120, 380, False],
        ]
        self.enemies = [
            Enemy(560, 535, 675), Enemy(1250, 1100, 1360),
            Enemy(1910, 1880, 1930), Enemy(2330, 2300, 2430),
            Enemy(2800, 2785, 3020),
        ]
        self.player = Box(80, FLOOR - PLAYER_H, PLAYER_W, PLAYER_H)
        self.vx = 0.0
        self.vy = 0.0
        self.grounded = True
        self.lives = 3
        self.invulnerable = 0
        self.score = 0
        self.state = "title"
        self.facing = 1
        self.ticks = 0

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
            enemy.x += enemy.direction * 1.15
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
            self.state = "won"
