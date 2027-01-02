"""Kiểm thử đơn vị cho interface.game_controller.

Chạy từ thư mục gốc project:
    python -m unittest discover -s tests -p "test_game_controller.py" -v

Các test dùng mock để không cần mở cửa sổ Pygame hoặc ghi scores.json thật.
"""

import unittest
from unittest.mock import MagicMock, patch

# Import controller sau khi môi trường project đã cài pygame và có đủ package.
from interface.game_controller import GameController


class TestGameController(unittest.TestCase):
    def make_controller(self):
        # Không gọi __init__ để tránh khởi tạo cửa sổ Pygame.
        controller = GameController.__new__(GameController)
        controller.snake = MagicMock()
        controller.snake.direction = (1, 0)
        controller.pending_directions = __import__("collections").deque(maxlen=1)
        controller.paused = False
        controller.pause_started = None
        controller.accumulator = 0.0
        controller.started_at = 100.0
        controller.elapsed_seconds = 0
        controller.food = None
        controller.rules = MagicMock()
        controller.rules.current_level_id = 1
        controller.rules.current_level.base_speed = 7.0
        controller.rules.get_current_speed.return_value = 7.0
        controller.best_score = 0
        controller.score = 0
        controller._score_saved = False
        controller.state = "playing"
        return controller

    def test_initial_state_is_menu(self):
        # Kiểm tra yêu cầu thiết kế: controller mới khởi tạo ở menu.
        # Dùng mock các dependency để không tạo cửa sổ thật.
        with patch("interface.game_controller.pygame.init"), \
             patch("interface.game_controller.pygame.display.set_caption"), \
             patch("interface.game_controller.pygame.display.set_mode"), \
             patch("interface.game_controller.pygame.time.Clock"), \
             patch("interface.game_controller.Board"), \
             patch("interface.game_controller.GameRules"), \
             patch.object(GameController, "_load_best_score"):
            controller = GameController()
        self.assertEqual(controller.state, "menu")

    def test_queue_direction_accepts_perpendicular_turn(self):
        controller = self.make_controller()
        controller.queue_direction((0, -1))
        self.assertEqual(list(controller.pending_directions), [(0, -1)])

    def test_queue_direction_rejects_reverse_turn(self):
        controller = self.make_controller()
        controller.queue_direction((-1, 0))
        self.assertEqual(list(controller.pending_directions), [])

    def test_queue_direction_keeps_only_one_pending_turn(self):
        controller = self.make_controller()
        controller.queue_direction((0, -1))
        controller.queue_direction((0, 1))
        self.assertEqual(len(controller.pending_directions), 1)
        self.assertEqual(controller.pending_directions[-1], (0, -1))

    def test_step_interval_uses_level_interval(self):
        controller = self.make_controller()
        controller._update_step_interval()
        self.assertAlmostEqual(controller.step_interval, 0.180)

    def test_step_interval_applies_slow_multiplier(self):
        controller = self.make_controller()
        controller.rules.get_current_speed.return_value = 7.0 / 1.5
        controller._update_step_interval()
        self.assertAlmostEqual(controller.step_interval, 0.180 * 1.5)

    def test_save_score_calls_score_manager_once(self):
        controller = self.make_controller()
        controller.score = 30
        with patch("interface.game_controller.score_manager.cap_nhat_diem",
                   return_value=30) as save:
            controller._save_score_once()
            controller._save_score_once()
        save.assert_called_once_with("Player", 30)
        self.assertEqual(controller.best_score, 30)

    def test_victory_can_continue_only_before_extra_play(self):
        controller = self.make_controller()
        controller.state = "victory"
        controller.mode = "official"
        controller._no_placement_win = False
        controller.screen = MagicMock()
        controller._text = MagicMock()
        controller._button = MagicMock()

        for has_continued, expected in (
            (False, {"save", "continue"}),
            (True, {"replay", "home"}),
        ):
            with self.subTest(has_continued=has_continued):
                controller._continued_after_victory = has_continued
                controller._draw_result((0, 0))
                self.assertEqual(set(controller._result_buttons), expected)

    def test_practice_score_does_not_change_official_record(self):
        controller = self.make_controller()
        controller.mode = "practice"
        controller.best_score = 80
        controller.rules.score = 130
        controller.rules.is_game_over = False
        controller.rules.is_level_cleared = False
        controller.rules.is_victory = False
        controller.board = MagicMock()
        controller.food = MagicMock()
        controller.food.is_expired.return_value = False

        with patch("interface.game_controller.move_one_step", return_value=(None, None)):
            controller.update_game()

        self.assertEqual(controller.score, 130)
        self.assertEqual(controller.best_score, 80)


if __name__ == "__main__":
    unittest.main()
