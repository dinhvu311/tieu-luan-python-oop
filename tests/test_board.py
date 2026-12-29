"""Kiểm thử đơn vị cho lớp Board (core/board.py)."""

import unittest

from core.board import Board


class TestBoard(unittest.TestCase):
    """Kiểm tra kiểm biên, 3 loại va chạm, trường hợp đuôi rời và danh sách ô trống."""

    def test_is_inside_5x4_grid(self):
        board = Board(5, 4)
        self.assertTrue(board.is_inside((0, 0)))
        self.assertTrue(board.is_inside((4, 3)))
        self.assertFalse(board.is_inside((5, 3)))
        self.assertFalse(board.is_inside((4, 4)))
        self.assertFalse(board.is_inside((-1, 0)))

    def test_collision_wall(self):
        board = Board(5, 4)
        body = [(2, 1), (1, 1), (0, 1)]
        self.assertEqual(board.collision_reason((5, 1), body, grow=False), "wall")
        self.assertEqual(board.collision_reason((-1, 1), body, grow=False), "wall")
        self.assertEqual(board.collision_reason((2, -1), body, grow=False), "wall")
        self.assertEqual(board.collision_reason((2, 4), body, grow=False), "wall")

    def test_collision_obstacle(self):
        board = Board(5, 4, obstacles=[(3, 1)])
        body = [(2, 1), (1, 1), (0, 1)]
        self.assertEqual(board.collision_reason((3, 1), body, grow=False), "obstacle")

    def test_collision_self_and_tail_vacating(self):
        board = Board(5, 4)
        # Thân rắn tạo hình chữ U: đầu (2, 1), thân (2, 2), (1, 2), đuôi (1, 1)
        body = [(2, 1), (2, 2), (1, 2), (1, 1)]

        # Đâm vào phần thân không phải đuôi -> "self"
        self.assertEqual(board.collision_reason((2, 2), body, grow=False), "self")
        self.assertEqual(board.collision_reason((1, 2), body, grow=False), "self")

        # Đi vào ô đuôi (1, 1) khi không tăng dài -> an toàn vì đuôi vừa rời đi
        self.assertIsNone(board.collision_reason((1, 1), body, grow=False))

        # Đi vào ô đuôi (1, 1) khi tăng dài -> "self" vì đuôi ở lại
        self.assertEqual(board.collision_reason((1, 1), body, grow=True), "self")

    def test_collision_safe_step(self):
        board = Board(5, 4, obstacles=[(4, 3)])
        body = [(2, 1), (1, 1), (0, 1)]
        self.assertIsNone(board.collision_reason((3, 1), body, grow=False))

    def test_free_cells_excludes_obstacles_and_body(self):
        board = Board(3, 2, obstacles=[(0, 0)])
        body = [(1, 0), (2, 0)]
        free = board.free_cells(body)
        self.assertEqual(set(free), {(0, 1), (1, 1), (2, 1)})
        self.assertEqual(len(free), 3)

    def test_free_cells_full_board_returns_empty_list(self):
        board = Board(2, 2, obstacles=[(0, 0), (1, 0)])
        body = [(0, 1), (1, 1)]
        self.assertEqual(board.free_cells(body), [])

    def test_invalid_grow_raises_type_error(self):
        board = Board(5, 4)
        with self.assertRaises(TypeError):
            board.collision_reason((1, 1), [(0, 1)], grow="no")

    def test_board_init_and_obstacle_validation(self):
        with self.assertRaises(ValueError):
            Board(0, 4)
        with self.assertRaises(ValueError):
            Board(5, -1)
        with self.assertRaises(ValueError):
            Board(True, 4)
        with self.assertRaises(ValueError):
            Board(5, 4, obstacles=[(5, 0)])

        board = Board(5, 4)
        board.add_obstacle((2, 2))
        self.assertTrue(board.is_obstacle((2, 2)))
        self.assertFalse(board.is_valid_position((2, 2)))
        board.remove_obstacle((2, 2))
        self.assertFalse(board.is_obstacle((2, 2)))
        self.assertTrue(board.is_valid_position((2, 2)))

    def test_position_object_and_empty_body(self):
        class DummyPos:
            def __init__(self, x, y):
                self.x = x
                self.y = y

        board = Board(5, 4, obstacles=[DummyPos(4, 3)])
        self.assertEqual(board.collision_reason(DummyPos(4, 3), [], grow=False), "obstacle")
        self.assertIsNone(board.collision_reason(DummyPos(1, 1), [], grow=False))
        self.assertEqual(
            board.collision_reason(DummyPos(1, 1), [DummyPos(2, 1), DummyPos(1, 1)], grow=True),
            "self",
        )
        self.assertIsNone(
            board.collision_reason(DummyPos(1, 1), [DummyPos(2, 1), DummyPos(1, 1)], grow=False)
        )
        free = board.free_cells([DummyPos(0, 0)])
        self.assertNotIn((4, 3), free)
        self.assertNotIn((0, 0), free)
        self.assertEqual(len(free), 5 * 4 - 2)


if __name__ == "__main__":
    unittest.main()
