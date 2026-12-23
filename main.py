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

from world import FLOOR, FPS, HEIGHT, WIDTH, WORLD_WIDTH, World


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

    def draw(self):
        self.canvas.clear()
        scale, offset_x, offset_y = self.viewport()
        if scale <= 0:
            return
        w = self.world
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

            self.rect(0, 0, WIDTH, HEIGHT, "#1c3554")
            self.oval(745, 55, 100, 100, "#ffeabb")
            self.oval(775, 44, 80, 86, "#1c3554")
            shift = (camera * .18) % 260
            for x in range(-200, WIDTH + 400, 260):
                self.polygon([(x - shift, 410), (x + 180 - shift, 180),
                              (x + 350 - shift, 410)], "#304963")
                self.polygon([(x + 115 - shift, 265), (x + 180 - shift, 180),
                              (x + 245 - shift, 265)], "#829ba7")
            self.rect(0, 410, WIDTH, 190, "#2c5360")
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
                    y = FLOOR - 34
                    self.oval(x + 2, y + 4, 32, 30, "#e8f4ec")
                    self.polygon([(x + 4, y + 9), (x + 18, y - 9),
                                  (x + 32, y + 9)], "#ca5759")
                    self.oval(x + 15, y - 12, 7, 7, "#fff5df")
                    self.oval(x + 10, y + 14, 4, 4, "#263e4c")
                    self.oval(x + 23, y + 14, 4, 4, "#263e4c")
                    self.polygon([(x + 17, y + 20), (x + 27, y + 22),
                                  (x + 17, y + 24)], "#e99a5c")
            goal = WORLD_WIDTH - 75 - camera
            if -120 < goal < WIDTH + 100:
                self.rect(goal - 4, 315, 8, FLOOR - 315, "#f3e7d0")
                self.polygon([(goal + 4, 320), (goal + 80, 340),
                              (goal + 4, 365)], "#df635c")
                self.text(goal + 4, 292, "HOME", 12, "#fff1ce", True)
            if not w.invulnerable or w.invulnerable // 5 % 2 == 0:
                self.draw_player(w.player.x - camera, w.player.y, w.facing)

            self.rect(20, 18, 290, 60, "#182d42")
            self.text(37, 37, "HOLLY'S SNOWY ADVENTURE", 14, "#fff3d4", True, "left")
            self.text(37, 60, f"GIFTS {w.score}/{len(w.gifts)}    LIVES {w.lives}",
                      14, "#ffd3b4", True, "left")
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
                    title, detail = "HOME FOR THE HOLIDAYS!", f"You collected {w.score} of {len(w.gifts)} presents."
                else:
                    title, detail = "A LITTLE SNOWED UNDER", f"You collected {w.score} of {len(w.gifts)} presents."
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
    title = "Holly's Snowy Adventure"

    def build(self):
        self.game = GameView()
        return self.game

    def on_pause(self):
        self.game.clear_input()
        self.game.accumulator = 0
        return True


if __name__ == "__main__":
    HollyApp().run()
