"""Định nghĩa các thực thể chính trong trò chơi: Snake và Food."""

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

VALID_DIRECTIONS = {UP, DOWN, LEFT, RIGHT}

_DIRECTION_ALIASES = {
    "UP": UP,
    "DOWN": DOWN,
    "LEFT": LEFT,
    "RIGHT": RIGHT,
}


def _normalize_pos(pos):
    """Chuẩn hóa tọa độ từ tuple/list (x, y) hoặc object có .x, .y về tuple (int, int)."""
    if hasattr(pos, "x") and hasattr(pos, "y"):
        x, y = pos.x, pos.y
    elif isinstance(pos, (tuple, list)) and len(pos) == 2:
        x, y = pos
    else:
        raise TypeError("Tọa độ phải là tuple/list (x, y) hoặc đối tượng có thuộc tính x, y.")

    if (
        not isinstance(x, int)
        or isinstance(x, bool)
        or not isinstance(y, int)
        or isinstance(y, bool)
    ):
        raise TypeError("Giá trị tọa độ x, y phải là số nguyên.")

    return (x, y)


def _normalize_direction(direction):
    """Chuẩn hóa hướng di chuyển về vector (dx, dy) hợp lệ."""
    if isinstance(direction, str):
        key = direction.strip().upper()
        if key in _DIRECTION_ALIASES:
            return _DIRECTION_ALIASES[key]
        raise ValueError(f"Hướng di chuyển không hợp lệ: {direction!r}.")

    dx, dy = _normalize_pos(direction)
    if abs(dx) + abs(dy) != 1:
        raise ValueError("Hướng di chuyển phải là một trong 4 hướng ngang/dọc (|dx| + |dy| == 1).")

    return (dx, dy)


class Snake:
    """Biểu diễn đối tượng rắn trên bàn chơi lưới 2D."""

    def __init__(self, body=None, direction=RIGHT, start_pos=(5, 5), length=3):
        """Khởi tạo rắn với danh sách đốt thân và hướng di chuyển ban đầu.

        Quy ước:
            - body[0] là đầu rắn.
            - body[-1] là đuôi rắn.
        """
        self._direction = _normalize_direction(direction)
        self._direction_locked = False

        if body is not None:
            normalized_body = [_normalize_pos(part) for part in body]
            if not normalized_body:
                raise ValueError("Thân rắn phải có ít nhất một đốt.")
            if len(set(normalized_body)) != len(normalized_body):
                raise ValueError("Các đốt thân rắn ban đầu không được trùng tọa độ nhau.")
            self._body = normalized_body
        else:
            if not isinstance(length, int) or isinstance(length, bool) or length <= 0:
                raise ValueError("Độ dài ban đầu của rắn phải là số nguyên dương.")
            start_x, start_y = _normalize_pos(start_pos)
            dx, dy = self._direction
            self._body = [
                (start_x - i * dx, start_y - i * dy)
                for i in range(length)
            ]

    @property
    def body(self):
        """Danh sách tọa độ các đốt rắn từ đầu đến đuôi."""
        return list(self._body)

    @property
    def head(self):
        """Tọa độ đầu rắn hiện tại."""
        return self._body[0]

    @property
    def tail(self):
        """Tọa độ đuôi rắn hiện tại."""
        return self._body[-1]

    @property
    def direction(self):
        """Vector hướng di chuyển (dx, dy) hiện tại của rắn."""
        return self._direction

    def __len__(self):
        """Trả về chiều dài hiện tại của rắn."""
        return len(self._body)

    def occupies(self, pos):
        """Kiểm tra tọa độ pos có đang nằm trên thân rắn hay không."""
        return _normalize_pos(pos) in self._body

    def next_head(self):
        """Tính tọa độ đầu rắn ở bước tiếp theo theo hướng hiện tại."""
        head_x, head_y = self._body[0]
        dx, dy = self._direction
        return (head_x + dx, head_y + dy)

    def change_direction(self, new_direction):
        """Đổi hướng di chuyển của rắn.

        Trả về True nếu đổi hướng thành công, False nếu bị chặn
        (do ngược chiều 180 độ hoặc đã đổi hướng trong nhịp hiện tại).
        """
        dx, dy = _normalize_direction(new_direction)

        if self._direction_locked:
            return False

        cur_dx, cur_dy = self._direction
        if (dx, dy) == (-cur_dx, -cur_dy):
            return False

        if (dx, dy) != (cur_dx, cur_dy):
            self._direction = (dx, dy)
            self._direction_locked = True

        return True

    def set_direction(self, new_direction):
        """Bí danh (alias) của change_direction để tương thích cách gọi khác nhau."""
        return self.change_direction(new_direction)

    def advance(self, next_head=None, grow=False):
        """Cập nhật thân rắn sau một bước di chuyển hợp lệ.

        Tham số:
            next_head: Tọa độ đầu mới (nếu None sẽ tự tính theo hướng hiện tại).
            grow: True nếu rắn ăn mồi và dài thêm 1 đốt; False nếu di chuyển bình thường.
        """
        if not isinstance(grow, bool):
            raise TypeError("Tham số grow phải là kiểu bool (True/False).")

        target_head = self.next_head() if next_head is None else _normalize_pos(next_head)
        self._body.insert(0, target_head)

        if not grow:
            self._body.pop()

        self._direction_locked = False


class Food:
    """Biểu diễn thức ăn cơ bản trên bàn chơi."""

    def __init__(self, position, score=10, grow=True, kind="normal"):
        """Khởi tạo thức ăn tại tọa độ position."""
        if not isinstance(score, int) or isinstance(score, bool):
            raise TypeError("Điểm số của thức ăn phải là số nguyên.")
        if not isinstance(grow, bool):
            raise TypeError("Thuộc tính grow của thức ăn phải là kiểu bool.")

        self._position = _normalize_pos(position)
        self._score = score
        self._grow = grow
        self._kind = str(kind)

    @property
    def position(self):
        """Tọa độ (x, y) của thức ăn."""
        return self._position

    @property
    def score(self):
        """Điểm cộng khi rắn ăn thức ăn này."""
        return self._score

    def apply_effect(self):
        """Trả về thông tin hiệu ứng khi rắn ăn mồi (luôn có khóa 'grow' dạng bool)."""
        return {
            "grow": self._grow,
            "score": self._score,
            "kind": self._kind,
        }
