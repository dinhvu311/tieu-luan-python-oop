"""Quản lý lưới bàn chơi và chướng ngại vật cho Snake Adventure."""


class Board:
    """Biểu diễn bàn chơi dạng lưới 2D có kích thước cố định và tập chướng ngại vật."""

    def __init__(self, width, height, obstacles=None):
        """Khởi tạo bàn chơi với kích thước (width, height) và danh sách chướng ngại vật tùy chọn."""
        if not self._is_positive_int(width) or not self._is_positive_int(height):
            raise ValueError("Chiều rộng (width) và chiều cao (height) phải là số nguyên dương.")

        self._width = width
        self._height = height
        self._obstacles = set()

        if obstacles is not None:
            self.set_obstacles(obstacles)

    @staticmethod
    def _is_positive_int(value):
        """Kiểm tra giá trị có phải số nguyên dương (loại trừ bool vì bool kế thừa int)."""
        return isinstance(value, int) and not isinstance(value, bool) and value > 0

    @staticmethod
    def _normalize_pos(pos):
        """Chuẩn hóa tọa độ từ tuple/list (x, y) hoặc đối tượng Position(x, y) về tuple (x, y)."""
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

    @property
    def width(self):
        """Chiều rộng bàn chơi (chỉ đọc)."""
        return self._width

    @property
    def height(self):
        """Chiều cao bàn chơi (chỉ đọc)."""
        return self._height

    @property
    def obstacles(self):
        """Tập tọa độ chướng ngại vật hiện tại (trả về frozenset để bảo vệ dữ liệu nội bộ)."""
        return frozenset(self._obstacles)

    def is_within_bounds(self, pos):
        """Kiểm tra tọa độ pos có nằm trong biên [0, width) x [0, height) hay không."""
        x, y = self._normalize_pos(pos)
        return 0 <= x < self._width and 0 <= y < self._height

    def is_inside(self, cell):
        """Kiểm tra ô cell có nằm trong bàn chơi hay không (tên chuẩn theo bảng ghép code)."""
        return self.is_within_bounds(cell)

    def is_obstacle(self, pos):
        """Kiểm tra tọa độ pos có phải là chướng ngại vật hay không."""
        return self._normalize_pos(pos) in self._obstacles

    def is_valid_position(self, pos):
        """Kiểm tra tọa độ pos có nằm trong biên và không trùng chướng ngại vật hay không.

        Lưu ý: Chỉ kiểm tra điều kiện của bàn chơi (biên và vật cản), chưa kiểm tra
        thân rắn hay các thực thể động khác. Phần logic game cần kiểm tra thêm khi sinh mồi.
        """
        normalized = self._normalize_pos(pos)
        return self.is_within_bounds(normalized) and normalized not in self._obstacles

    def collision_reason(self, cell, body, grow=False):
        """Kiểm tra va chạm khi đầu rắn đi vào ô cell.

        Trả về:
            - "wall" nếu cell nằm ngoài biên bàn chơi.
            - "obstacle" nếu cell trùng chướng ngại vật.
            - "self" nếu cell trùng thân rắn (bỏ qua ô đuôi cuối nếu grow=False vì đuôi vừa rời đi).
            - None nếu bước đi an toàn.
        """
        if not isinstance(grow, bool):
            raise TypeError("Tham số grow phải là kiểu bool (True/False).")

        normalized_cell = self._normalize_pos(cell)

        if not self.is_inside(normalized_cell):
            return "wall"

        if normalized_cell in self._obstacles:
            return "obstacle"

        normalized_body = [self._normalize_pos(part) for part in body]
        occupied_body = normalized_body if grow else normalized_body[:-1]

        if normalized_cell in occupied_body:
            return "self"

        return None

    def free_cells(self, body=None):
        """Trả về danh sách các ô trống (x, y) hợp lệ để sinh thức ăn (không vướng vật cản và thân rắn)."""
        occupied = set()
        if body is not None:
            for part in body:
                occupied.add(self._normalize_pos(part))

        blocked = self._obstacles | occupied
        return [
            (x, y)
            for y in range(self._height)
            for x in range(self._width)
            if (x, y) not in blocked
        ]

    def add_obstacle(self, pos):
        """Thêm một chướng ngại vật vào bàn chơi; báo lỗi nếu tọa độ nằm ngoài biên."""
        normalized = self._normalize_pos(pos)
        if not self.is_within_bounds(normalized):
            raise ValueError(f"Tọa độ chướng ngại vật {normalized} nằm ngoài biên bàn chơi.")
        self._obstacles.add(normalized)

    def remove_obstacle(self, pos):
        """Xóa một chướng ngại vật tại tọa độ pos (không báo lỗi nếu ô đó không có chướng ngại vật)."""
        normalized = self._normalize_pos(pos)
        self._obstacles.discard(normalized)

    def clear_obstacles(self):
        """Xóa toàn bộ chướng ngại vật trên bàn chơi."""
        self._obstacles.clear()

    def set_obstacles(self, obstacles):
        """Nạp danh sách chướng ngại vật mới (thường dùng khi chuyển màn chơi)."""
        if obstacles is None:
            self.clear_obstacles()
            return

        new_obstacles = set()
        for pos in obstacles:
            normalized = self._normalize_pos(pos)
            if not self.is_within_bounds(normalized):
                raise ValueError(f"Tọa độ chướng ngại vật {normalized} nằm ngoài biên bàn chơi.")
            new_obstacles.add(normalized)

        self._obstacles = new_obstacles