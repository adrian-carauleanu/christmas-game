import importlib.util
import unittest


if importlib.util.find_spec("kivy"):
    from kivy.clock import Clock
    from kivy.core.window import Window
    from main import GameView
    from world import FLOOR, PLAYER_H
else:
    GameView = None


class Touch:
    def __init__(self, uid, x, y):
        self.uid = uid
        self.x, self.y = x, y
        self.grab_current = None

    @property
    def pos(self):
        return self.x, self.y

    def grab(self, widget):
        self.grab_current = widget

    def ungrab(self, _widget):
        self.grab_current = None


@unittest.skipIf(GameView is None, "Kivy is not installed")
class AndroidControlTests(unittest.TestCase):
    def setUp(self):
        self.game = GameView(size=(1000, 600))

    def tearDown(self):
        Clock.unschedule(self.game.update)
        Window.unbind(on_key_down=self.game.key_down, on_key_up=self.game.key_up)

    def test_move_and_jump_with_two_fingers(self):
        self.game.on_touch_down(Touch("start", 500, 300))
        right = Touch("right", 180, 70)
        jump = Touch("jump", 900, 70)
        self.game.on_touch_down(right)
        self.game.on_touch_down(jump)
        self.game.update(1 / 60)
        self.assertGreater(self.game.world.player.x, 80)
        self.assertLess(self.game.world.player.y, FLOOR - PLAYER_H)

        self.game.on_touch_up(right)
        self.game.on_touch_up(jump)
        self.assertFalse(self.game.controls)

    def test_touch_controls_follow_the_scaled_viewport(self):
        self.game.size = (1200, 600)
        self.game.on_touch_down(Touch("start", 600, 300))
        left = Touch("left", 160, 70)
        self.assertTrue(self.game.on_touch_down(left))
        self.assertEqual(self.game.controls["left"], "left")
        left.x = 280
        self.game.on_touch_move(left)
        self.assertEqual(self.game.controls["left"], "right")
        self.game.on_touch_up(left)

    def test_tap_to_restart_clears_input(self):
        self.game.world.state = "gameover"
        self.game.world.lives = 0
        self.game.keys.add(275)
        self.game.jump_requested = True
        self.game.on_touch_down(Touch("restart", 500, 300))
        self.assertEqual(self.game.world.state, "playing")
        self.assertEqual(self.game.world.lives, 3)
        self.assertFalse(self.game.keys)
        self.assertFalse(self.game.jump_requested)


if __name__ == "__main__":
    unittest.main()
