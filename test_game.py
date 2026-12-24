import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from game import Box, FLOOR, PLAYER_H, Game, World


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
        self.assertEqual(self.world.state, "won")
        self.world.state = "playing"
        self.world.lives = 1
        self.world.player.y = 700
        self.world.update()
        self.assertEqual(self.world.state, "gameover")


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

    def test_fullscreen_keyboard_controls(self):
        self.game.root.attributes.return_value = False
        self.game.key_down(SimpleNamespace(keysym="F11"))
        self.game.root.attributes.assert_called_with("-fullscreen", True)

        self.game.root.attributes.return_value = True
        self.game.key_down(SimpleNamespace(keysym="F11"))
        self.game.root.attributes.assert_called_with("-fullscreen", False)
        self.game.key_down(SimpleNamespace(keysym="Escape"))
        self.game.root.attributes.assert_called_with("-fullscreen", False)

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
