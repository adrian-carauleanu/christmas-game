import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from game import Box, FLOOR, LEVELS, PLAYER_H, Game, World


class WorldTests(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.world.state = "playing"

    def test_jump_and_land(self):
        self.world.update(jump=True)
        self.assertLess(self.world.player.y, FLOOR - PLAYER_H)
        for _ in range(60):
            self.world.update()
        self.assertEqual(self.world.player.y, FLOOR - PLAYER_H)
        self.assertTrue(self.world.grounded)

    def test_collect_present_only_once(self):
        self.world.player.x = 260
        self.world.update()
        self.world.update()
        self.assertEqual(self.world.score, 1)

    def test_falling_costs_life_and_preserves_presents(self):
        self.world.player.x = 260
        self.world.update()
        self.world.player.y = 700
        self.world.update()
        self.assertEqual(self.world.lives, 2)
        self.assertEqual(self.world.score, 1)
        self.assertEqual(self.world.player.x, 80)

    def test_stomping_enemy_bounces_player(self):
        enemy = self.world.enemies[0]
        self.world.player = Box(enemy.x, enemy.box.y - PLAYER_H - 2, 34, PLAYER_H)
        self.world.vy = 5
        self.world.grounded = False
        self.world.update()
        self.assertFalse(enemy.alive)
        self.assertLess(self.world.vy, 0)
        self.assertEqual(self.world.lives, 3)

    def test_goal_and_game_over(self):
        self.world.player.x = 3300
        self.world.update()
        self.assertEqual(self.world.level, 2)
        self.assertEqual(self.world.state, "playing")
        self.world.state = "playing"
        self.world.lives = 1
        self.world.player.y = 700
        self.world.update()
        self.assertEqual(self.world.state, "gameover")

    def test_completing_ten_levels_wins_and_preserves_lives(self):
        self.world.lives = 2
        self.world.score = 3
        for expected_level in range(2, len(LEVELS) + 1):
            self.world.player.x = 3300
            self.world.update()
            self.assertEqual(self.world.level, expected_level)
            self.assertEqual(self.world.player.x, 80)
            self.assertEqual(self.world.lives, 2)
            self.assertEqual(self.world.score, 3)
            self.assertEqual(self.world.state, "playing")

        self.world.player.x = 3300
        self.world.update()
        self.assertEqual(self.world.level, 10)
        self.assertEqual(self.world.state, "won")

    def test_gift_total_accumulates_across_levels(self):
        self.world.player.x = 260
        self.world.update()
        self.assertEqual(self.world.score, 1)

        self.world.player.x = 3300
        self.world.update()
        self.assertEqual(self.world.level, 2)
        self.assertEqual(self.world.score, 1)

        self.world.player.x = 250
        self.world.update()
        self.assertEqual(self.world.score, 2)
        self.assertEqual(
            self.world.total_gifts,
            sum(len(level["gifts"]) for level in LEVELS),
        )

    def test_later_levels_add_winter_enemy_types_and_backgrounds(self):
        self.assertEqual({enemy.kind for enemy in self.world.enemies}, {"snowman"})
        self.world._load_level(2)
        self.assertIn("gingerbread", {enemy.kind for enemy in self.world.enemies})
        self.world._load_level(3)
        self.assertIn("penguin", {enemy.kind for enemy in self.world.enemies})
        self.world._load_level(5)
        self.assertIn("reindeer", {enemy.kind for enemy in self.world.enemies})
        self.world._load_level(6)
        self.assertIn("rabbit", {enemy.kind for enemy in self.world.enemies})
        self.assertEqual(len({level["background"] for level in LEVELS}), 10)
        self.assertEqual(len({level["scene"] for level in LEVELS}), 10)

    def test_penguins_waddle_and_rabbits_hop(self):
        self.world._load_level(3)
        penguin = next(enemy for enemy in self.world.enemies if enemy.kind == "penguin")
        initial_waddle = penguin.waddle_x
        for _ in range(5):
            self.world.update()
        self.assertNotEqual(penguin.waddle_x, initial_waddle)

        self.world._load_level(6)
        rabbit = next(enemy for enemy in self.world.enemies if enemy.kind == "rabbit")
        for _ in range(70):
            self.world.update()
            if rabbit.jump_y < 0:
                break
        self.assertLess(rabbit.jump_y, 0)

    def test_losing_all_lives_ends_current_run_at_level(self):
        self.world._load_level(5)
        for _ in range(3):
            self.world.invulnerable = 0
            self.world.hurt()
        self.assertEqual(self.world.state, "gameover")
        self.assertEqual(self.world.level, 5)

    def test_first_level_layout_is_unchanged(self):
        self.assertEqual(len(LEVELS), 10)
        self.assertEqual(
            [(p.x, p.y, p.w, p.h) for p in self.world.platforms],
            [
                (0, FLOOR, 720, 90), (820, FLOOR, 770, 90),
                (1700, FLOOR, 780, 90), (2600, FLOOR, 800, 90),
                (390, 415, 150, 20), (550, 365, 100, 20),
                (935, 410, 145, 20), (1150, 335, 130, 20),
                (1400, 410, 120, 20), (1700, 405, 145, 20),
                (1970, 330, 130, 20), (2140, 410, 110, 20),
                (2650, 410, 135, 20), (2860, 335, 130, 20),
                (3060, 415, 120, 20),
            ],
        )
        self.assertEqual(
            [(gift[0], gift[1]) for gift in self.world.gifts],
            [
                (260, 475), (455, 380), (600, 330), (1000, 375),
                (1210, 300), (1460, 375), (1770, 370), (2030, 295),
                (2190, 375), (2710, 375), (2920, 300), (3120, 380),
            ],
        )
        self.assertEqual(
            [(enemy.x, enemy.left, enemy.right) for enemy in self.world.enemies],
            [
                (560, 535, 675), (1250, 1100, 1360), (1910, 1880, 1930),
                (2330, 2300, 2430), (2800, 2785, 3020),
            ],
        )


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.game = Game.__new__(Game)
        self.game.root = MagicMock()
        self.game.canvas = MagicMock()
        self.game.world = World()
        self.game.snow = []

    def test_draw_scales_and_centers_the_game(self):
        self.game.canvas.winfo_width.return_value = 1600
        self.game.canvas.winfo_height.return_value = 900
        self.game.draw()
        self.game.canvas.scale.assert_called_once_with("all", 0, 0, 1.5, 1.5)
        self.game.canvas.move.assert_called_once_with("all", 50, 0)

    def test_every_level_scene_and_enemy_sprite_draws(self):
        self.game.canvas.winfo_width.return_value = 1000
        self.game.canvas.winfo_height.return_value = 600
        for level in range(1, len(LEVELS) + 1):
            self.game.world._load_level(level)
            self.game.draw()

    def test_village_houses_scroll_at_background_parallax_speed(self):
        self.game.draw_scene("candy_village", 0)
        first_house_at_start = self.game.canvas.create_rectangle.call_args_list[0].args[0]
        self.game.canvas.reset_mock()
        self.game.draw_scene("candy_village", 100)
        first_house_after_camera_move = self.game.canvas.create_rectangle.call_args_list[0].args[0]

        self.assertEqual(first_house_at_start, 80)
        self.assertEqual(first_house_after_camera_move, 32)

    def test_fullscreen_keyboard_controls(self):
        self.game.root.attributes.return_value = False
        self.game.key_down(SimpleNamespace(keysym="F11"))
        self.game.root.attributes.assert_called_with("-fullscreen", True)

        self.game.root.attributes.return_value = True
        self.game.key_down(SimpleNamespace(keysym="F11"))
        self.game.root.attributes.assert_called_with("-fullscreen", False)
        self.game.key_down(SimpleNamespace(keysym="Escape"))
        self.game.root.attributes.assert_called_with("-fullscreen", False)

    def test_game_over_restart_starts_at_level_one(self):
        self.game.world._load_level(5)
        self.game.world.state = "gameover"
        self.game.keys = {"left"}
        self.game.key_down(SimpleNamespace(keysym="Return"))

        self.assertEqual(self.game.world.level, 1)
        self.assertEqual(self.game.world.lives, 3)
        self.assertEqual(self.game.world.state, "playing")
        self.assertFalse(self.game.keys)

    def test_non_windows_window_uses_png_icon(self):
        root = MagicMock()
        with (
            patch("game.sys.platform", "linux"),
            patch("game.tk.Canvas"),
            patch("game.tk.PhotoImage") as photo_image,
            patch.object(Game, "loop"),
        ):
            game = Game(root)

        self.assertTrue(photo_image.call_args.kwargs["file"].endswith("icon.png"))
        root.iconphoto.assert_called_once_with(True, photo_image.return_value)
        self.assertIs(game.window_icon, photo_image.return_value)


if __name__ == "__main__":
    unittest.main()
