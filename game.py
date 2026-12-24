"""A small, self-contained Christmas platform game."""

import math
import random
import sys
import time
import tkinter as tk
from pathlib import Path

from world import (
    Box, Enemy, FLOOR, FPS, HEIGHT, LEVELS, PLAYER_H, PLAYER_W, WIDTH,
    WORLD_WIDTH, World,
)
from version import __version__


class Game:
    def __init__(self, root):
        self.root = root
        root.title(f"Holly's Snowy Adventure v{__version__}")
        if sys.platform == "win32":
            root.iconbitmap(str(Path(__file__).resolve().with_name("icon.ico")))
        else:
            self.window_icon = tk.PhotoImage(
                file=str(Path(__file__).resolve().with_name("icon.png"))
            )
            root.iconphoto(True, self.window_icon)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0, bg="#172943")
        self.canvas.pack(fill="both", expand=True)
        self.world = World()
        self.keys = set()
        self.jump_requested = False
        self.accumulator = 0.0
        self.last_time = time.perf_counter()
        randomizer = random.Random(25)
        self.snow = [(randomizer.randrange(WIDTH), randomizer.randrange(HEIGHT),
                      randomizer.choice((2, 2, 3)), randomizer.uniform(0.5, 1.5))
                     for _ in range(75)]
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        root.bind("<FocusOut>", self.clear_keys)
        self.loop()

    def key_down(self, event):
        key = event.keysym.lower()
        if key == "f11":
            self.root.attributes("-fullscreen", not self.root.attributes("-fullscreen"))
            return
        if key == "escape":
            self.root.attributes("-fullscreen", False)
            return
        if key in ("return", "kp_enter"):
            if self.world.state == "title":
                self.world.state = "playing"
            elif self.world.state in ("won", "gameover"):
                self.world = World()
                self.world.state = "playing"
                self.keys.clear()
            return
        if key in ("space", "up", "w") and key not in self.keys:
            self.jump_requested = True
        self.keys.add(key)

    def key_up(self, event):
        self.keys.discard(event.keysym.lower())

    def clear_keys(self, _event):
        self.keys.clear()
        self.jump_requested = False

    def loop(self):
        now = time.perf_counter()
        self.accumulator += min(now - self.last_time, 0.1)
        self.last_time = now
        while self.accumulator >= 1 / FPS:
            self.world.update(
                left=bool(self.keys & {"left", "a"}),
                right=bool(self.keys & {"right", "d"}),
                jump=self.jump_requested,
            )
            self.jump_requested = False
            self.accumulator -= 1 / FPS
        self.draw()
        self.root.after(16, self.loop)

    def draw_tree(self, x, ground, scale=1):
        c = self.canvas
        c.create_rectangle(x - 6 * scale, ground - 20 * scale, x + 6 * scale, ground, fill="#74514d", outline="")
        for i in range(3):
            y = ground - (25 + i * 22) * scale
            span = (33 - i * 6) * scale
            c.create_polygon(x, y - 42 * scale, x - span, y + 9 * scale,
                             x + span, y + 9 * scale, fill=("#265d59" if i != 1 else "#306e65"), outline="")
            c.create_line(x - span * .75, y, x, y - 5 * scale, x + span * .75, y,
                          fill="#c6e7dc", width=max(1, int(2 * scale)))

    def draw_scene(self, scene, camera):
        c = self.canvas
        if scene in ("aurora", "aurora_summit"):
            colors = ("#39c9a0", "#6588e8", "#b25ec4") if scene == "aurora" else (
                "#43e0b0", "#6b83f0", "#d365b4"
            )
            for offset, fill in zip((0, 1, 2), colors):
                y = 90 + offset * 40
                c.create_polygon(35, y + 22, 190, y - 18, 360, y + 10,
                                 535, y - 26, 720, y + 4, 930, y - 20,
                                 970, y - 1, 720, y + 28, 535, y - 2,
                                 360, y + 35, 190, y + 8, 35, y + 43,
                                 fill=fill, outline="")
            if scene == "aurora_summit":
                for x, y, size in (
                    (65, 82, 3), (170, 190, 2), (290, 72, 3), (405, 145, 2),
                    (555, 65, 3), (680, 175, 2), (810, 90, 3), (930, 185, 2),
                ):
                    c.create_oval(x, y, x + size, y + size, fill="#fff1c2", outline="")
        elif scene == "ice_caves":
            for x, width, length in (
                (35, 55, 170), (145, 75, 235), (285, 48, 135),
                (430, 80, 210), (590, 52, 175), (730, 76, 230),
                (900, 65, 160),
            ):
                c.create_polygon(x, 0, x + width, 0, x + width / 2, length,
                                 fill="#b9edf0", outline="")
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
                    base = 410
                    top = base - height
                    c.create_rectangle(x, top + 20, x + width, base, fill=wall, outline="")
                    c.create_polygon(x - 9, top + 22, x + width / 2, top - 8,
                                     x + width + 9, top + 22, fill=roof, outline="")
                    for window_x in (x + 15, x + width - 31):
                        c.create_rectangle(window_x, top + 34, window_x + 16,
                                           top + 50, fill="#ffe8a6", outline="")
            if scene == "north_pole":
                pole_x = WORLD_WIDTH - 180 - camera * 0.48
                if -20 < pole_x < WIDTH + 20:
                    c.create_rectangle(pole_x, 165, pole_x + 11, 410,
                                       fill="#fff5df", outline="")
                    for y in range(175, 390, 40):
                        c.create_polygon(pole_x, y, pole_x + 11, y + 18,
                                         pole_x + 11, y + 34, pole_x, y + 16,
                                         fill="#df635c", outline="")
                    c.create_polygon(pole_x + 11, 164, pole_x + 62, 177,
                                     pole_x + 11, 190, fill="#df635c", outline="")
        elif scene == "frozen_lake":
            for y, width, fill in (
                (350, 240, "#b8edf0"), (377, 180, "#d5fbfa"),
                (397, 270, "#92d4e0"),
            ):
                c.create_polygon(0, y, width, y - 14, width + 95, y - 7,
                                 455, y + 4, 620, y - 5, 815, y + 2,
                                 1000, y - 10, 1000, y + 8, 620, y + 13,
                                 430, y + 12, 210, y + 4, 0, y + 14,
                                 fill=fill, outline="")
        elif scene == "frosted_forest":
            for x, size in ((20, 1.0), (160, .8), (290, 1.15), (460, .85),
                            (620, 1.05), (790, .8), (930, 1.1)):
                self.draw_tree(x, 410, size)
        elif scene == "starfall":
            for x, y, size in (
                (65, 82, 3), (170, 190, 2), (290, 72, 3), (405, 145, 2),
                (555, 65, 3), (680, 175, 2), (810, 90, 3), (930, 185, 2),
            ):
                c.create_oval(x, y, x + size, y + size, fill="#fff1c2", outline="")

    def draw_enemy(self, enemy, x, y):
        c = self.canvas
        if enemy.kind == "gingerbread":
            c.create_oval(x + 9, y - 4, x + 27, y + 14, fill="#a8663f", outline="#f4d9a8", width=2)
            c.create_oval(x + 4, y + 10, x + 32, y + 34, fill="#a8663f", outline="#f4d9a8", width=2)
            c.create_line(x + 7, y + 15, x, y + 22, x + 7, y + 25,
                          fill="#f4d9a8", width=3)
            c.create_line(x + 29, y + 15, x + 36, y + 22, x + 29, y + 25,
                          fill="#f4d9a8", width=3)
            c.create_oval(x + 13, y + 3, x + 16, y + 6, fill="#fff3d4", outline="")
            c.create_oval(x + 21, y + 3, x + 24, y + 6, fill="#fff3d4", outline="")
            for button_y in (y + 17, y + 24, y + 30):
                c.create_oval(x + 16, button_y, x + 20, button_y + 4, fill="#df635c", outline="")
        elif enemy.kind == "penguin":
            c.create_oval(x + 3, y + 1, x + 33, y + 34, fill="#263e4c", outline="#a8c9c4", width=2)
            c.create_oval(x + 10, y + 11, x + 27, y + 32, fill="#fff5df", outline="")
            c.create_oval(x + 10, y + 8, x + 14, y + 12, fill="#fff5df", outline="")
            c.create_oval(x + 23, y + 8, x + 27, y + 12, fill="#fff5df", outline="")
            c.create_polygon(x + 15, y + 14, x + 25, y + 14, x + 20, y + 19,
                             fill="#e99a5c", outline="")
            c.create_line(x + 8, y + 23, x + 28, y + 23, fill="#d75455", width=4)
        elif enemy.kind == "reindeer":
            c.create_oval(x + 3, y + 12, x + 33, y + 34, fill="#9b6749", outline="#604736", width=2)
            c.create_oval(x + 10, y + 1, x + 29, y + 21, fill="#b77c52", outline="#604736", width=2)
            c.create_line(x + 13, y + 5, x + 9, y - 5, x + 5, y - 7,
                          fill="#604736", width=3)
            c.create_line(x + 9, y - 1, x + 13, y - 4, fill="#604736", width=2)
            c.create_line(x + 26, y + 5, x + 30, y - 5, x + 34, y - 7,
                          fill="#604736", width=3)
            c.create_line(x + 30, y - 1, x + 26, y - 4, fill="#604736", width=2)
            c.create_oval(x + 17, y + 10, x + 22, y + 15, fill="#df635c", outline="")
            c.create_oval(x + 15, y + 19, x + 24, y + 30, fill="#f3e7d0", outline="")
        elif enemy.kind == "rabbit":
            c.create_oval(x + 4, y + 11, x + 32, y + 34, fill="#e7ddd0", outline="#9e9489", width=2)
            c.create_oval(x + 10, y + 2, x + 28, y + 22, fill="#f3e7d0", outline="#9e9489", width=2)
            c.create_oval(x + 10, y - 16, x + 17, y + 6, fill="#f3e7d0", outline="#9e9489")
            c.create_oval(x + 20, y - 17, x + 27, y + 6, fill="#f3e7d0", outline="#9e9489")
            c.create_oval(x + 15, y + 10, x + 18, y + 13, fill="#263e4c", outline="")
            c.create_oval(x + 24, y + 10, x + 27, y + 13, fill="#263e4c", outline="")
            c.create_oval(x + 19, y + 15, x + 23, y + 19, fill="#df8190", outline="")
        else:
            c.create_oval(x + 2, y + 4, x + 34, y + 34, fill="#e8f4ec", outline="#a8c9c4", width=2)
            c.create_polygon(x + 4, y + 9, x + 18, y - 9, x + 32, y + 9,
                             fill="#ca5759", outline="")
            c.create_oval(x + 15, y - 12, x + 22, y - 5, fill="#fff5df", outline="")
            c.create_oval(x + 10, y + 14, x + 14, y + 18, fill="#263e4c", outline="")
            c.create_oval(x + 23, y + 14, x + 27, y + 18, fill="#263e4c", outline="")
            c.create_polygon(x + 17, y + 20, x + 27, y + 22, x + 17, y + 24,
                             fill="#e99a5c", outline="")

    def draw(self):
        c = self.canvas
        c.delete("all")
        canvas_width, canvas_height = c.winfo_width(), c.winfo_height()
        scale = min(canvas_width / WIDTH, canvas_height / HEIGHT)

        def font(size, weight="normal"):
            return ("Arial", max(1, round(size * scale)), weight)

        w = self.world
        sky, moon, moon_shade, mountain, snowy_peak, ground = w.background
        camera = max(0, min(WORLD_WIDTH - WIDTH, w.player.x - 280))
        c.create_rectangle(0, 0, WIDTH, HEIGHT, fill=sky, outline="")
        c.create_oval(745, 55, 845, 155, fill=moon, outline="")
        c.create_oval(775, 44, 855, 130, fill=moon_shade, outline="")
        for x in range(-200, WIDTH + 400, 260):
            shift = (camera * .18) % 260
            c.create_polygon(x - shift, 410, x + 180 - shift, 180,
                             x + 350 - shift, 410, fill=mountain, outline="")
            c.create_polygon(x + 115 - shift, 265, x + 180 - shift, 180,
                             x + 245 - shift, 265, x + 210 - shift, 250,
                             x + 180 - shift, 265, x + 155 - shift, 250,
                             fill=snowy_peak, outline="")
        self.draw_scene(w.scene, camera)
        c.create_rectangle(0, 410, WIDTH, HEIGHT, fill=ground, outline="")
        for x in range(-100, WORLD_WIDTH + 200, 150):
            sx = x - camera * .48
            if -100 < sx < WIDTH + 100:
                self.draw_tree(sx, 484, .65 + (x % 300 == 0) * .2)
        for x, y, size, speed in self.snow:
            sy = (y + w.ticks * speed) % HEIGHT
            sx = (x + math.sin((w.ticks + y) / 50) * 12) % WIDTH
            c.create_oval(sx, sy, sx + size, sy + size, fill="#d9eff0", outline="")

        for p in w.platforms:
            x = p.x - camera
            if x + p.w < 0 or x > WIDTH:
                continue
            c.create_rectangle(x, p.y, x + p.w, p.y + p.h, fill="#855b52", outline="")
            c.create_rectangle(x, p.y, x + p.w, p.y + 9, fill="#eaf7ed", outline="")
            c.create_rectangle(x, p.y + 9, x + p.w, p.y + 13, fill="#aecfc9", outline="")
            if p.h > 20:
                for dot in range(int(x) + 25, int(x + p.w), 65):
                    c.create_oval(dot, p.y + 33, dot + 6, p.y + 38, fill="#a77d69", outline="")

        for x, y, collected in w.gifts:
            sx = x - camera
            if not collected and -20 < sx < WIDTH + 20:
                bob = math.sin((w.ticks + x) / 15) * 3
                c.create_rectangle(sx - 11, y - 9 + bob, sx + 11, y + 10 + bob, fill="#e76262", outline="#ffb6a0", width=2)
                c.create_rectangle(sx - 3, y - 10 + bob, sx + 3, y + 10 + bob, fill="#ffe29a", outline="")
                c.create_line(sx - 12, y - 2 + bob, sx + 12, y - 2 + bob, fill="#ffe29a", width=3)
                c.create_oval(sx - 9, y - 16 + bob, sx, y - 9 + bob, outline="#ffe29a", width=2)
                c.create_oval(sx, y - 16 + bob, sx + 9, y - 9 + bob, outline="#ffe29a", width=2)

        for enemy in w.enemies:
            if not enemy.alive:
                continue
            x = enemy.x - camera
            if -50 < x < WIDTH + 50:
                self.draw_enemy(
                    enemy, x + enemy.waddle_x,
                    FLOOR - 34 + enemy.jump_y + enemy.waddle_y,
                )

        goal = WORLD_WIDTH - 75 - camera
        if -120 < goal < WIDTH + 100:
            c.create_rectangle(goal - 4, 315, goal + 4, FLOOR, fill="#f3e7d0", outline="")
            c.create_polygon(goal + 4, 320, goal + 80, 340, goal + 4, 365, fill="#df635c", outline="")
            c.create_text(goal + 27, 342, text="★", fill="#ffe7a4", font=font(19, "bold"))
            c.create_text(goal + 4, 292, text="HOME", fill="#fff1ce", font=font(12, "bold"))

        if not w.invulnerable or w.invulnerable // 5 % 2 == 0:
            self.draw_player(w.player.x - camera, w.player.y, w.facing)

        c.create_rectangle(20, 18, 345, 78, fill="#182d42", outline="#668b88", width=2)
        c.create_text(37, 36, text="HOLLY'S SNOWY ADVENTURE", anchor="w", fill="#fff3d4", font=font(11, "bold"))
        c.create_text(37, 60, text=f"LEVEL {w.level}/{len(LEVELS)}   GIFTS {w.score}/{w.total_gifts}   LIVES {'♥ ' * w.lives}",
                      anchor="w", fill="#ffd3b4", font=font(11, "bold"))
        c.create_text(WIDTH - 20, 30, text="MOVE  ← → / A D    •    JUMP  SPACE",
                      anchor="e", fill="#e2efea", font=font(10, "bold"))

        if w.state != "playing":
            c.create_rectangle(205, 168, 795, 423, fill="#182d42", outline="#b4d5c6", width=3)
            if w.state == "title":
                title, line1, line2 = "HOLLY'S SNOWY ADVENTURE", "A little holiday platform adventure", "Collect presents and find your way home!"
            elif w.state == "won":
                title, line1, line2 = "HOME FOR THE HOLIDAYS!", f"You collected {w.score} of {w.total_gifts} presents.", "A wonderfully snowy adventure!"
            else:
                title, line1, line2 = "A LITTLE SNOWED UNDER", f"You collected {w.score} of {w.total_gifts} presents.", "Every adventure deserves another try."
            c.create_text(500, 217, text=title, fill="#fff1ce", font=font(23, "bold"))
            c.create_text(500, 268, text=line1, fill="#d2e7db", font=font(15))
            c.create_text(500, 299, text=line2, fill="#d2e7db", font=font(13))
            c.create_text(500, 352, text="PRESS ENTER TO " + ("START" if w.state == "title" else "PLAY AGAIN"),
                          fill="#ffd28c", font=font(14, "bold"))
            c.create_text(500, 388, text="Jump on snowfolk • Watch out for gaps • F11: Full screen",
                          fill="#a8c9c4", font=font(10))

        offset_x = (canvas_width - WIDTH * scale) / 2
        offset_y = (canvas_height - HEIGHT * scale) / 2
        c.scale("all", 0, 0, scale, scale)
        c.move("all", offset_x, offset_y)
        if offset_x > 0:
            c.create_rectangle(0, 0, offset_x, canvas_height, fill="#172943", outline="")
            c.create_rectangle(canvas_width - offset_x, 0, canvas_width, canvas_height, fill="#172943", outline="")
        if offset_y > 0:
            c.create_rectangle(0, 0, canvas_width, offset_y, fill="#172943", outline="")
            c.create_rectangle(0, canvas_height - offset_y, canvas_width, canvas_height, fill="#172943", outline="")

    def draw_player(self, x, y, facing):
        c = self.canvas
        c.create_oval(x + 3, y + 40, x + 16, y + 48, fill="#473f46", outline="")
        c.create_oval(x + 19, y + 40, x + 32, y + 48, fill="#473f46", outline="")
        c.create_rectangle(x + 7, y + 23, x + 28, y + 42, fill="#d75455", outline="")
        c.create_rectangle(x + 4, y + 24, x + 30, y + 28, fill="#f7e9c9", outline="")
        c.create_oval(x + 7, y + 7, x + 28, y + 26, fill="#f5c7a6", outline="")
        eye = x + (22 if facing > 0 else 11)
        c.create_oval(eye, y + 15, eye + 3, y + 18, fill="#283747", outline="")
        c.create_polygon(x + 5, y + 11, x + 17, y - 5, x + 30, y + 11, fill="#d75455", outline="")
        c.create_rectangle(x + 4, y + 9, x + 30, y + 13, fill="#fff3dd", outline="")
        c.create_oval(x + 14, y - 8, x + 21, y - 1, fill="#fff3dd", outline="")
        c.create_rectangle(x + 8, y + 27, x + 27, y + 31, fill="#4a8f77", outline="")
        c.create_rectangle(x + 9, y + 29, x + 14, y + 37, fill="#4a8f77", outline="")


def main():
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
