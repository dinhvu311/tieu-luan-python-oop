
# Kiểm tra các quy tắc hiệu ứng thức ăn trong game

import unittest
from unittest.mock import patch
import pygame

# Import Game và Food từ chương trình game chính
from mechanics.tai_game import Game, Food


# Tạo lớp kiểm thử các chức năng của thức ăn
class FoodLogicTests(unittest.TestCase):

    # Khởi động Pygame trước khi chạy kiểm thử
    @classmethod
    def setUpClass(cls):
        pygame.init()

    # Khởi tạo game mới trước mỗi bài kiểm thử
    def setUp(self):
        self.game = Game()

    # Kiểm tra quy tắc tăng trưởng của thức ăn
    def test_growth_rules(self):

        # Thức ăn bình thường sẽ làm rắn lớn lên
        self.assertTrue(
            self.game.apply_effect(Food((1, 1), "normal"))
        )

        # Thức ăn vàng không làm rắn lớn lên
        self.assertFalse(
            self.game.apply_effect(Food((1, 1), "gold"))
        )

        # Thức ăn làm chậm không làm rắn lớn lên
        self.assertFalse(
            self.game.apply_effect(Food((1, 1), "slow"))
        )
        
    # Kiểm tra thức ăn vàng khi đã hết thời gian tồn tại
    def test_expired_gold_is_replaced_before_move(self):

        # Tạo thức ăn vàng xuất hiện tại vị trí (16, 12)
        old_food = Food((16, 12), "gold", spawn_time=10.0)

        # Gán thức ăn vàng vào game
        self.game.food = old_food

        # Giả lập thời gian hiện tại là 16 giây
        with patch(
            "mechanics.tai_game.time.monotonic",
            return_value=16.0
        ):

            # Giả lập tạo thức ăn mới
            with patch.object(
                self.game,
                "new_food",
                return_value=Food((20, 20), "normal")
            ) as new_food:

                # Giả lập chức năng di chuyển
                with patch.object(
                    self.game,
                    "move_one_step"
                ) as move:

                    # Cập nhật trạng thái game
                    self.game.update(0.12)

        # Kiểm tra thức ăn mới đã được tạo đúng một lần
        new_food.assert_called_once_with()

        # Kiểm tra nhân vật đã di chuyển đúng một lần
        move.assert_called_once()

        # Đảm bảo thức ăn cũ không còn được sử dụng
        self.assertIsNot(
            move.call_args.args[0],
            old_food
        )

        # Kiểm tra thức ăn mới là thức ăn bình thường
        self.assertEqual(
            move.call_args.args[0].type,
            "normal"
        )


# Chạy chương trình kiểm thử khi mở file trực tiếp
if __name__ == "__main__":
    unittest.main()
