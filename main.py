"""Touch-friendly Kivy frontend for Holly's Snowy Adventure."""

import math
import random
from functools import lru_cache

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.core.window import Window
from kivy.graphics import (
    Color, Ellipse, Mesh, PopMatrix, PushMatrix, Rectangle, Scale,
    StencilPop, StencilPush, StencilUnUse, StencilUse, Translate,
)
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

from world import FLOOR, FPS, HEIGHT, LEVELS, WIDTH, WORLD_WIDTH, World
from version import __version__


@lru_cache(maxsize=128)
def color(value):
    return tuple(get_color_from_hex(value))


@lru_cache(maxsize=128)
def text_texture(text, size, bold):
    label = CoreLabel(text=text, font_size=size, bold=bold)
    label.refresh()
    return label.texture


class GameView(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.world = World()
        self.controls = {}
        self.keys = set()
        self.jump_requested = False
        self.accumulator = 0.0
        rng = random.Random(25)
        self.snow = [(rng.randrange(WIDTH), rng.randrange(HEIGHT),
                      rng.choice((2, 2, 3)), rng.uniform(.5, 1.5))
                     for _ in range(75)]
        Window.bind(on_key_down=self.key_down, on_key_up=self.key_up)
        Clock.schedule_interval(self.update, 1 / FPS)

    def viewport(self):
        scale = min(self.width / WIDTH, self.height / HEIGHT)
        return scale, self.x + (self.width - WIDTH * scale) / 2, self.y + (self.height - HEIGHT * scale) / 2

    def control_at(self, touch):
        scale, x, y = self.viewport()
        if scale <= 0:
            return None
        x = (touch.x - x) / scale
        y = HEIGHT - (touch.y - y) / scale
        if not 460 <= y <= 590:
            return None
        if 20 <= x <= 125:
            return "left"
        if 135 <= x <= 240:
            return "right"
        if 835 <= x <= 980:
            return "jump"
        return None

    def set_control(self, touch, control):
        previous = self.controls.get(touch.uid)
        if control == "jump" and previous != "jump":
            self.jump_requested = True
        self.controls[touch.uid] = control

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        if self.world.state != "playing":
            if self.world.state != "title":
                self.world = World()
            self.clear_input()
            self.world.state = "playing"
            return True
        control = self.control_at(touch)
        if control:
            touch.grab(self)
            self.set_control(touch, control)
            return True
        return False

    def on_touch_move(self, touch):
        if touch.grab_current is self:
            self.set_control(touch, self.control_at(touch))
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            self.controls.pop(touch.uid, None)
            touch.ungrab(self)
            return True
        return False

    def key_down(self, _window, key, _scancode, _text, _modifiers):
        if key in (13, 32) and self.world.state != "playing":
            if self.world.state != "title":
                self.world = World()
            self.clear_input()
            self.world.state = "playing"
            return True
        if key in (32, 273, ord("w")) and key not in self.keys:
            self.jump_requested = True
        self.keys.add(key)
        return False

    def key_up(self, _window, key, _scancode):
        self.keys.discard(key)
        return False

    def clear_input(self):
        self.controls.clear()
        self.keys.clear()
        self.jump_requested = False

    def update(self, dt):
        self.accumulator += min(dt, .1)
        while self.accumulator >= 1 / FPS:
            active = self.controls.values()
            self.world.update(
                left="left" in active or bool(self.keys & {276, ord("a")}),
                right="right" in active or bool(self.keys & {275, ord("d")}),
                jump=self.jump_requested,
            )
            self.jump_requested = False
            self.accumulator -= 1 / FPS
        self.draw()

    def rect(self, x, y, w, h, fill):
        Color(*color(fill))
        Rectangle(pos=(x, HEIGHT - y - h), size=(w, h))

    def oval(self, x, y, w, h, fill):
        Color(*color(fill))
        Ellipse(pos=(x, HEIGHT - y - h), size=(w, h))

    def polygon(self, points, fill):
        Color(*color(fill))
        vertices = []
        for x, y in points:
            vertices.extend((x, HEIGHT - y, 0, 0))
        indices = []
        for i in range(1, len(points) - 1):
            indices.extend((0, i, i + 1))
        Mesh(vertices=vertices, indices=indices, mode="triangles")

    def text(self, x, y, text, size, fill, bold=False, align="center"):
        texture = text_texture(text, size, bold)
        width, height = texture.size
        if align == "center":
            x -= width / 2
        elif align == "right":
            x -= width
        Color(*color(fill))
        Rectangle(texture=texture, pos=(x, HEIGHT - y - height / 2), size=texture.size)

    def tree(self, x, ground, scale):
        self.rect(x - 6 * scale, ground - 20 * scale, 12 * scale, 20 * scale, "#74514d")
        for i in range(3):
            y = ground - (25 + i * 22) * scale
            span = (33 - i * 6) * scale
            self.polygon([(x, y - 42 * scale), (x - span, y + 9 * scale),
                          (x + span, y + 9 * scale)], "#306e65" if i == 1 else "#265d59")

    def draw_scene(self, scene, camera):
        if scene in ("aurora", "aurora_summit"):
            colors = ("#39c9a0", "#6588e8", "#b25ec4") if scene == "aurora" else (
                "#43e0b0", "#6b83f0", "#d365b4"
            )
            for offset, fill in zip((0, 1, 2), colors):
                y = 90 + offset * 40
                self.polygon([(35, y + 22), (190, y - 18), (360, y + 10),
                              (535, y - 26), (720, y + 4), (930, y - 20),
                              (970, y - 1), (720, y + 28), (535, y - 2),
                              (360, y + 35), (190, y + 8), (35, y + 43)], fill)
            if scene == "aurora_summit":
                for x, y in ((65, 82), (170, 190), (290, 72), (405, 145),
                             (555, 65), (680, 175), (810, 90), (930, 185)):
                    self.oval(x, y, 4, 4, "#fff1c2")
        elif scene == "ice_caves":
            for x, width, length in (
                (35, 55, 170), (145, 75, 235), (285, 48, 135),
                (430, 80, 210), (590, 52, 175), (730, 76, 230),
                (900, 65, 160),
            ):
                self.polygon([(x, 0), (x + width, 0), (x + width / 2, length)], "#b9edf0")
        elif scene in ("candy_village", "gingerbread_town", "north_pole"):
            wall = "#e8c68b" if scene == "gingerbread_town" else "#e5d8c8"
            roof = "#d75455" if scene != "gingerbread_town" else "#8d493f"
            for offset in range(-1, 5):
                for house_x, width, height in (
                    (80, 82, 60), (250, 105, 88), (470, 76, 54),
                    (700, 112, 82), (900, 78, 64),
                ):
                    x = house_x + offset * 1000 - camera * 0.48
                    if x + width < -20 or x > WIDTH + 20:
                        continue
                    top = 410 - height
                    self.rect(x, top + 20, width, height - 20, wall)
                    self.polygon([(x - 9, top + 22), (x + width / 2, top - 8),
                                  (x + width + 9, top + 22)], roof)
                    for window_x in (x + 15, x + width - 31):
                        self.rect(window_x, top + 34, 16, 16, "#ffe8a6")
            if scene == "north_pole":
                pole_x = WORLD_WIDTH - 180 - camera * 0.48
                if -20 < pole_x < WIDTH + 20:
                    self.rect(pole_x, 165, 11, 245, "#fff5df")
                    for y in range(175, 390, 40):
                        self.polygon([(pole_x, y), (pole_x + 11, y + 18),
                                      (pole_x + 11, y + 34), (pole_x, y + 16)],
                                     "#df635c")
                    self.polygon([(pole_x + 11, 164), (pole_x + 62, 177),
                                  (pole_x + 11, 190)], "#df635c")
        elif scene == "frozen_lake":
            for y, fill in ((350, "#b8edf0"), (377, "#d5fbfa"), (397, "#92d4e0")):
                self.polygon([(0, y), (240, y - 14), (335, y - 7),
                              (455, y + 4), (620, y - 5), (815, y + 2),
                              (1000, y - 10), (1000, y + 8), (620, y + 13),
                              (430, y + 12), (210, y + 4), (0, y + 14)], fill)
        elif scene == "frosted_forest":
            for x, size in ((20, 1.0), (160, .8), (290, 1.15), (460, .85),
                            (620, 1.05), (790, .8), (930, 1.1)):
                self.tree(x, 410, size)
        elif scene == "starfall":
            for x, y in ((65, 82), (170, 190), (290, 72), (405, 145),
                         (555, 65), (680, 175), (810, 90), (930, 185)):
                self.oval(x, y, 4, 4, "#fff1c2")

    def draw_enemy(self, enemy, x, y):
        if enemy.kind == "gingerbread":
            self.oval(x + 9, y - 4, 18, 18, "#a8663f")
            self.oval(x + 4, y + 10, 28, 24, "#a8663f")
            self.rect(x, y + 17, 9, 4, "#f4d9a8")
            self.rect(x + 27, y + 17, 9, 4, "#f4d9a8")
            self.oval(x + 13, y + 3, 3, 3, "#fff3d4")
            self.oval(x + 21, y + 3, 3, 3, "#fff3d4")
            for button_y in (y + 17, y + 24, y + 30):
                self.oval(x + 16, button_y, 4, 4, "#df635c")
        elif enemy.kind == "penguin":
            self.oval(x + 3, y + 1, 30, 33, "#263e4c")
            self.oval(x + 10, y + 11, 17, 21, "#fff5df")
            self.oval(x + 10, y + 8, 4, 4, "#fff5df")
            self.oval(x + 23, y + 8, 4, 4, "#fff5df")
            self.polygon([(x + 15, y + 14), (x + 25, y + 14),
                          (x + 20, y + 19)], "#e99a5c")
            self.rect(x + 8, y + 22, 20, 4, "#d75455")
        elif enemy.kind == "reindeer":
            self.oval(x + 3, y + 12, 30, 22, "#9b6749")
            self.oval(x + 10, y + 1, 19, 20, "#b77c52")
            self.polygon([(x + 13, y + 6), (x + 9, y - 5), (x + 5, y - 7),
                          (x + 8, y - 1), (x + 13, y - 3)], "#604736")
            self.polygon([(x + 26, y + 6), (x + 30, y - 5), (x + 34, y - 7),
                          (x + 31, y - 1), (x + 26, y - 3)], "#604736")
            self.oval(x + 17, y + 10, 5, 5, "#df635c")
            self.oval(x + 15, y + 19, 9, 11, "#f3e7d0")
        elif enemy.kind == "rabbit":
            self.oval(x + 4, y + 11, 28, 23, "#e7ddd0")
            self.oval(x + 10, y + 2, 18, 20, "#f3e7d0")
            self.oval(x + 10, y - 16, 7, 22, "#f3e7d0")
            self.oval(x + 20, y - 17, 7, 23, "#f3e7d0")
            self.oval(x + 15, y + 10, 3, 3, "#263e4c")
            self.oval(x + 24, y + 10, 3, 3, "#263e4c")
            self.oval(x + 19, y + 15, 4, 4, "#df8190")
        else:
            self.oval(x + 2, y + 4, 32, 30, "#e8f4ec")
            self.polygon([(x + 4, y + 9), (x + 18, y - 9),
                          (x + 32, y + 9)], "#ca5759")
            self.oval(x + 15, y - 12, 7, 7, "#fff5df")
            self.oval(x + 10, y + 14, 4, 4, "#263e4c")
            self.oval(x + 23, y + 14, 4, 4, "#263e4c")
            self.polygon([(x + 17, y + 20), (x + 27, y + 22),
                          (x + 17, y + 24)], "#e99a5c")

    def draw(self):
        self.canvas.clear()
        scale, offset_x, offset_y = self.viewport()
        if scale <= 0:
            return
        w = self.world
        sky, moon, moon_shade, mountain, snowy_peak, ground = w.background
        camera = max(0, min(WORLD_WIDTH - WIDTH, w.player.x - 280))
        with self.canvas:
            Color(*color("#172943"))
            Rectangle(pos=self.pos, size=self.size)
            StencilPush()
            Rectangle(pos=(offset_x, offset_y), size=(WIDTH * scale, HEIGHT * scale))
            StencilUse()
            PushMatrix()
            Translate(offset_x, offset_y)
            Scale(scale, scale, 1)

            self.rect(0, 0, WIDTH, HEIGHT, sky)
            self.oval(745, 55, 100, 100, moon)
            self.oval(775, 44, 80, 86, moon_shade)
            shift = (camera * .18) % 260
            for x in range(-200, WIDTH + 400, 260):
                self.polygon([(x - shift, 410), (x + 180 - shift, 180),
                              (x + 350 - shift, 410)], mountain)
                self.polygon([(x + 115 - shift, 265), (x + 180 - shift, 180),
                              (x + 245 - shift, 265)], snowy_peak)
            self.draw_scene(w.scene, camera)
            self.rect(0, 410, WIDTH, 190, ground)
            for x in range(-100, WORLD_WIDTH + 200, 150):
                sx = x - camera * .48
                if -100 < sx < WIDTH + 100:
                    self.tree(sx, 484, .65 + (x % 300 == 0) * .2)
            for x, y, size, speed in self.snow:
                self.oval((x + math.sin((w.ticks + y) / 50) * 12) % WIDTH,
                          (y + w.ticks * speed) % HEIGHT, size, size, "#d9eff0")
            for platform in w.platforms:
                x = platform.x - camera
                if x + platform.w < 0 or x > WIDTH:
                    continue
                self.rect(x, platform.y, platform.w, platform.h, "#855b52")
                self.rect(x, platform.y, platform.w, 9, "#eaf7ed")
                self.rect(x, platform.y + 9, platform.w, 4, "#aecfc9")
            for x, y, collected in w.gifts:
                x -= camera
                if not collected and -20 < x < WIDTH + 20:
                    y += math.sin((w.ticks + x + camera) / 15) * 3
                    self.rect(x - 11, y - 9, 22, 19, "#e76262")
                    self.rect(x - 3, y - 10, 6, 20, "#ffe29a")
                    self.rect(x - 12, y - 3, 24, 3, "#ffe29a")
            for enemy in w.enemies:
                x = enemy.x - camera
                if enemy.alive and -50 < x < WIDTH + 50:
                    self.draw_enemy(
                        enemy, x + enemy.waddle_x,
                        FLOOR - 34 + enemy.jump_y + enemy.waddle_y,
                    )
            goal = WORLD_WIDTH - 75 - camera
            if -120 < goal < WIDTH + 100:
                self.rect(goal - 4, 315, 8, FLOOR - 315, "#f3e7d0")
                self.polygon([(goal + 4, 320), (goal + 80, 340),
                              (goal + 4, 365)], "#df635c")
                self.text(goal + 4, 292, "HOME", 12, "#fff1ce", True)
            if not w.invulnerable or w.invulnerable // 5 % 2 == 0:
                self.draw_player(w.player.x - camera, w.player.y, w.facing)

            self.rect(20, 18, 290, 78, "#182d42")
            self.text(37, 33, "HOLLY'S SNOWY ADVENTURE", 13, "#fff3d4", True, "left")
            self.text(37, 55, f"LEVEL {w.level}/{len(LEVELS)}", 12, "#ffd3b4", True, "left")
            self.text(37, 75, f"GIFTS {w.score}/{w.total_gifts}    LIVES {w.lives}",
                      12, "#ffd3b4", True, "left")
            if w.state == "playing":
                active = self.controls.values()
                for x, width, name, label in ((20, 105, "left", "<"),
                                              (135, 105, "right", ">"),
                                              (835, 145, "jump", "JUMP")):
                    self.rect(x, 475, width, 105, "#527d77dd" if name in active else "#182d42bb")
                    self.text(x + width / 2, 527, label, 28, "#fff1ce", True)
            else:
                self.rect(205, 168, 590, 255, "#182d42")
                if w.state == "title":
                    title, detail = "HOLLY'S SNOWY ADVENTURE", "Collect presents and find your way home!"
                elif w.state == "won":
                    title, detail = "HOME FOR THE HOLIDAYS!", f"You collected {w.score} of {w.total_gifts} presents."
                else:
                    title, detail = "A LITTLE SNOWED UNDER", f"You collected {w.score} of {w.total_gifts} presents."
                self.text(500, 217, title, 26, "#fff1ce", True)
                self.text(500, 275, detail, 18, "#d2e7db")
                self.text(500, 340, "TAP TO START" if w.state == "title" else "TAP TO PLAY AGAIN",
                          20, "#ffd28c", True)
                self.text(500, 388, "Move and jump with the on-screen buttons", 14, "#a8c9c4")
            PopMatrix()
            StencilUnUse()
            Rectangle(pos=(offset_x, offset_y), size=(WIDTH * scale, HEIGHT * scale))
            StencilPop()

    def draw_player(self, x, y, facing):
        self.oval(x + 3, y + 40, 13, 8, "#473f46")
        self.oval(x + 19, y + 40, 13, 8, "#473f46")
        self.rect(x + 7, y + 23, 21, 19, "#d75455")
        self.rect(x + 4, y + 24, 26, 4, "#f7e9c9")
        self.oval(x + 7, y + 7, 21, 19, "#f5c7a6")
        self.oval(x + (22 if facing > 0 else 11), y + 15, 3, 3, "#283747")
        self.polygon([(x + 5, y + 11), (x + 17, y - 5), (x + 30, y + 11)], "#d75455")
        self.rect(x + 4, y + 9, 26, 4, "#fff3dd")
        self.oval(x + 14, y - 8, 7, 7, "#fff3dd")
        self.rect(x + 8, y + 27, 19, 4, "#4a8f77")
        self.rect(x + 9, y + 29, 5, 8, "#4a8f77")


class HollyApp(App):
    title = f"Holly's Snowy Adventure v{__version__}"

    def build(self):
        self.game = GameView()
        return self.game

    def on_pause(self):
        self.game.clear_input()
        self.game.accumulator = 0
        return True


if __name__ == "__main__":
    HollyApp().run()
