"""Quản lý cấu hình 3 màn chơi, thông số độ khó và bố cục vật cản cho Snake Adventure (B1)."""

from abc import ABC, abstractmethod
import math

DEFAULT_GRID_WIDTH = 20
DEFAULT_GRID_HEIGHT = 16
DEFAULT_START_POS = (10, 8)
DEFAULT_START_DIRECTION = (1, 0)
DEFAULT_START_LENGTH = 3


class BaseLevel(ABC):
    """Lớp trừu tượng biểu diễn cấu hình một màn chơi (truy cập được cả qua thuộc tính và khóa dict)."""

    def __init__(
        self,
        level_id,
        name,
        step_ms,
        target_score,
        width=DEFAULT_GRID_WIDTH,
        height=DEFAULT_GRID_HEIGHT,
        start_pos=DEFAULT_START_POS,
        start_direction=DEFAULT_START_DIRECTION,
        start_length=DEFAULT_START_LENGTH,
    ):
        """Khởi tạo đầy đủ kích thước bàn, thời gian bước (ms), vị trí xuất phát và mốc điểm."""
        if not self._is_positive_int(level_id):
            raise ValueError("Mã màn chơi (level_id) phải là số nguyên dương.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tên màn chơi (name) không được để trống.")
        if not self._is_positive_int(step_ms):
            raise ValueError("Thời gian mỗi bước (step_ms) phải là số nguyên dương (đơn vị: ms).")
        if not self._is_positive_int(target_score):
            raise ValueError("Điểm mục tiêu (target_score) phải là số nguyên dương.")
        if not self._is_positive_int(width) or not self._is_positive_int(height):
            raise ValueError("Kích thước bàn chơi (width, height) phải là số nguyên dương.")
        if not self._is_positive_int(start_length):
            raise ValueError("Chiều dài rắn ban đầu (start_length) phải là số nguyên dương.")

        norm_start = self._normalize_pos(start_pos)
        norm_dir = self._normalize_pos(start_direction)
        if abs(norm_dir[0]) + abs(norm_dir[1]) != 1:
            raise ValueError("Hướng xuất phát (start_direction) phải là một trong 4 hướng đơn vị.")

        spawn_body = tuple(
            (norm_start[0] - i * norm_dir[0], norm_start[1] - i * norm_dir[1])
            for i in range(start_length)
        )
        for bx, by in spawn_body:
            if not (0 <= bx < width and 0 <= by < height):
                raise ValueError("Thân rắn tại vị trí xuất phát nằm ngoài biên bàn chơi.")

        self._level_id = level_id
        self._name = name.strip()
        self._step_ms = step_ms
        self._base_speed = 1000.0 / float(step_ms)
        self._target_score = target_score
        self._width = width
        self._height = height
        self._start_pos = norm_start
        self._start_direction = norm_dir
        self._start_length = start_length
        self._spawn_body = spawn_body

    @staticmethod
    def _is_positive_int(value):
        """Kiểm tra số nguyên dương (loại trừ kiểu bool tương tự core/board.py)."""
        return isinstance(value, int) and not isinstance(value, bool) and value > 0

    @staticmethod
    def _normalize_pos(pos):
        """Chuẩn hóa tọa độ về tuple (x, y) gồm hai số nguyên."""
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
    def level_id(self):
        """Mã định danh màn chơi (1, 2, 3)."""
        return self._level_id

    @property
    def level_number(self):
        """Số thứ tự màn chơi (1, 2, 3) đồng bộ với tên tham số get_level(level_number)."""
        return self._level_id

    @property
    def name(self):
        """Tên hiển thị của màn chơi."""
        return self._name

    @property
    def width(self):
        """Chiều rộng lưới bàn chơi mặc định của màn (20 ô)."""
        return self._width

    @property
    def height(self):
        """Chiều cao lưới bàn chơi mặc định của màn (16 ô)."""
        return self._height

    @property
    def grid_size(self):
        """Kích thước bàn chơi dạng tuple (width, height)."""
        return (self._width, self._height)

    @property
    def step_ms(self):
        """Thời gian giữa hai bước di chuyển của rắn ở màn này (đơn vị: mili-giây)."""
        return self._step_ms

    @property
    def base_speed(self):
        """Tốc độ di chuyển gốc tương đương của rắn (đơn vị: số ô mỗi giây = 1000 / step_ms)."""
        return self._base_speed

    @property
    def target_score(self):
        """Mốc điểm cần đạt để qua màn (hoặc chiến thắng ở màn 3)."""
        return self._target_score

    @property
    def start_pos(self):
        """Tọa độ đầu rắn lúc bắt đầu màn chơi."""
        return self._start_pos

    @property
    def start_direction(self):
        """Vector hướng di chuyển ban đầu của rắn."""
        return self._start_direction

    @property
    def start_length(self):
        """Chiều dài ban đầu của rắn khi vào màn."""
        return self._start_length

    @property
    def spawn_body(self):
        """Tuple tọa độ các đốt thân rắn lúc mới xuất phát (từ đầu đến đuôi)."""
        return self._spawn_body

    @property
    def obstacles(self):
        """Tập hợp frozenset các ô vật cản của màn trên lưới chuẩn (width x height)."""
        return self.build_obstacles(self._width, self._height, safe_cells=self._spawn_body)

    @staticmethod
    def default_spawn_safe_zone(width, height):
        """Trả về vùng an toàn ở giữa bàn chơi để rắn xuất phát và có đường đi ban đầu."""
        cx, cy = width // 2, height // 2
        safe = set()
        for dx in range(-3, 4):
            for dy in range(-1, 2):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < width and 0 <= ny < height:
                    safe.add((nx, ny))
        return frozenset(safe)

    @abstractmethod
    def _generate_raw_obstacles(self, width, height):
        """Sinh tập tọa độ vật cản theo thiết kế riêng của từng màn."""

    def build_obstacles(self, width=None, height=None, safe_cells=None):
        """Tạo tập tọa độ vật cản hợp lệ trong biên [0, width) x [0, height) và chừa vùng xuất phát."""
        w = self._width if width is None else width
        h = self._height if height is None else height
        if not self._is_positive_int(w) or not self._is_positive_int(h):
            raise ValueError("Chiều rộng (width) và chiều cao (height) phải là số nguyên dương.")

        protected = set(self.default_spawn_safe_zone(w, h))
        if (w, h) == (self._width, self._height):
            protected.update(self._spawn_body)

        if safe_cells is not None:
            cells_iterable = safe_cells.body if hasattr(safe_cells, "body") else safe_cells
            for cell in cells_iterable:
                protected.add(self._normalize_pos(cell))

        valid_obstacles = set()
        for pos in self._generate_raw_obstacles(w, h):
            x, y = self._normalize_pos(pos)
            if 0 <= x < w and 0 <= y < h and (x, y) not in protected:
                valid_obstacles.add((x, y))

        return frozenset(valid_obstacles)

    def apply_to_board(self, board, safe_cells=None):
        """Nạp trực tiếp vật cản của màn chơi này vào đối tượng Board (core/board.py)."""
        if not hasattr(board, "width") or not hasattr(board, "height") or not hasattr(board, "set_obstacles"):
            raise TypeError("Đối tượng board phải là thể hiện hợp lệ của lớp Board (core/board.py).")

        obstacles = self.build_obstacles(board.width, board.height, safe_cells=safe_cells)
        board.set_obstacles(obstacles)
        return obstacles

    def to_dict(self):
        """Xuất toàn bộ cấu hình màn chơi ra dict để dễ tra cứu khi ghép code."""
        return {
            "level_number": self._level_id,
            "level_id": self._level_id,
            "name": self._name,
            "width": self._width,
            "height": self._height,
            "grid_size": self.grid_size,
            "obstacles": self.obstacles,
            "start_pos": self._start_pos,
            "start_direction": self._start_direction,
            "direction": self._start_direction,
            "start_length": self._start_length,
            "spawn_body": self._spawn_body,
            "step_ms": self._step_ms,
            "target_score": self._target_score,
            "base_speed": self._base_speed,
        }

    def __getitem__(self, key):
        """Cho phép đọc cấu hình màn theo cú pháp dict (ví dụ level['step_ms'], level['obstacles'])."""
        return self.to_dict()[key]

    def __contains__(self, key):
        """Hỗ trợ kiểm tra khóa 'key in level'."""
        return key in self.to_dict()

    def get(self, key, default=None):
        """Tương thích phương thức dict.get(key, default)."""
        return self.to_dict().get(key, default)


class Level1Easy(BaseLevel):
    """Màn 1: Lưới 20x16, nhịp bước 180 ms, 0 ô vật cản, mốc qua màn 50 điểm."""

    def __init__(self):
        super().__init__(
            level_id=1,
            name="Màn 1: Khởi Đầu (Dễ)",
            step_ms=180,
            target_score=50,
        )

    def _generate_raw_obstacles(self, width, height):
        return set()


class Level2Medium(BaseLevel):
    """Màn 2: Lưới 20x16, nhịp bước 145 ms, 6 ô vật cản đối xứng, mốc qua màn 120 điểm."""

    def __init__(self):
        super().__init__(
            level_id=2,
            name="Màn 2: Hành Lang (Trung bình)",
            step_ms=145,
            target_score=120,
        )

    def _generate_raw_obstacles(self, width, height):
        if width < 8 or height < 8:
            return set()

        # Hai thanh chắn ngang đối xứng phía trên và phía dưới (mỗi thanh 3 ô -> tổng đúng 6 ô vật cản)
        top_y = max(1, height // 4)
        bottom_y = height - 1 - top_y
        start_x = (width // 2) - 1

        obstacles = set()
        for offset in range(3):
            x = start_x + offset
            if 0 <= x < width:
                obstacles.add((x, top_y))
                obstacles.add((x, bottom_y))

        return obstacles


class Level3Hard(BaseLevel):
    """Màn 3: Lưới 20x16, nhịp bước 110 ms, 12 ô vật cản (4 góc chữ L), mốc thắng 200 điểm."""

    def __init__(self):
        super().__init__(
            level_id=3,
            name="Màn 3: Mê Cung Đá (Khó)",
            step_ms=110,
            target_score=200,
        )

    def _generate_raw_obstacles(self, width, height):
        if width < 8 or height < 8:
            return set()

        # Bốn cụm góc chữ L đối xứng (mỗi góc 3 ô x 4 góc = đúng 12 ô vật cản)
        margin_x = max(2, width // 6)
        margin_y = max(2, height // 5)
        corners = [
            (margin_x, margin_y, 1, 1),
            (width - 1 - margin_x, margin_y, -1, 1),
            (margin_x, height - 1 - margin_y, 1, -1),
            (width - 1 - margin_x, height - 1 - margin_y, -1, -1),
        ]

        obstacles = set()
        for cx, cy, sx, sy in corners:
            obstacles.add((cx, cy))
            obstacles.add((cx + sx, cy))
            obstacles.add((cx, cy + sy))

        return obstacles


class LevelManager:
    """Quản lý danh sách các màn chơi, lựa chọn độ khó và chuyển màn tự động trên Board."""

    def __init__(self, levels=None):
        """Khởi tạo bộ quản lý với 3 màn mặc định (hoặc danh sách màn tùy chỉnh)."""
        default_levels = [Level1Easy(), Level2Medium(), Level3Hard()] if levels is None else list(levels)
        if not default_levels:
            raise ValueError("Danh sách màn chơi không được rỗng.")

        self._levels = []
        seen_ids = set()
        for lvl in default_levels:
            if not isinstance(lvl, BaseLevel):
                raise TypeError("Mỗi màn chơi trong LevelManager phải kế thừa từ BaseLevel.")
            if lvl.level_id in seen_ids:
                raise ValueError(f"Trùng mã màn chơi level_id={lvl.level_id}.")
            seen_ids.add(lvl.level_id)
            self._levels.append(lvl)

        self._current_index = 0

    @property
    def levels(self):
        """Tuple các màn chơi hiện có (chỉ đọc)."""
        return tuple(self._levels)

    @property
    def total_levels(self):
        """Tổng số màn chơi."""
        return len(self._levels)

    @property
    def current_level(self):
        """Đối tượng màn chơi hiện tại."""
        return self._levels[self._current_index]

    @property
    def current_level_id(self):
        """Mã level_id của màn chơi hiện tại."""
        return self.current_level.level_id

    @property
    def has_next_level(self):
        """Kiểm tra phía sau còn màn chơi tiếp theo hay không."""
        return self._current_index + 1 < len(self._levels)

    def get_level(self, level_number):
        """Tìm và trả về cấu hình màn chơi theo level_number (1, 2, 3); báo ValueError nếu sai."""
        if not BaseLevel._is_positive_int(level_number):
            raise ValueError("Mã màn chơi (level_number) phải là số nguyên dương (không nhận bool).")
        for lvl in self._levels:
            if lvl.level_id == level_number:
                return lvl
        valid_ids = [lvl.level_id for lvl in self._levels]
        raise ValueError(
            f"Không tìm thấy màn chơi có level_number={level_number}. Các mã hợp lệ: {valid_ids}."
        )

    def select_level(self, level_number, board=None, safe_cells=None):
        """Chọn màn theo level_number và nạp vật cản vào Board trước khi cập nhật trạng thái."""
        if not BaseLevel._is_positive_int(level_number):
            raise ValueError("Mã màn chơi (level_number) phải là số nguyên dương (không nhận bool).")
        for idx, lvl in enumerate(self._levels):
            if lvl.level_id == level_number:
                if board is not None:
                    lvl.apply_to_board(board, safe_cells=safe_cells)
                self._current_index = idx
                return lvl

        valid_ids = [lvl.level_id for lvl in self._levels]
        raise ValueError(
            f"Không tìm thấy màn chơi có level_number={level_number}. Các mã hợp lệ: {valid_ids}."
        )

    def should_advance(self, current_score):
        """Kiểm tra điểm hiện tại đã đạt mốc qua màn hiện tại hay chưa."""
        if (
            not isinstance(current_score, (int, float))
            or isinstance(current_score, bool)
            or not math.isfinite(current_score)
        ):
            raise TypeError("Điểm số (current_score) phải là số hữu hạn.")
        return current_score >= self.current_level.target_score

    def advance_level(self, board=None, safe_cells=None):
        """Chuyển sang màn kế tiếp (nạp vật cản vào Board trước khi đổi chỉ số)."""
        if not self.has_next_level:
            return False

        next_index = self._current_index + 1
        if board is not None:
            self._levels[next_index].apply_to_board(board, safe_cells=safe_cells)
        self._current_index = next_index
        return True

    def reset(self, board=None, safe_cells=None):
        """Đưa tiến trình về lại màn đầu tiên (nạp vật cản vào Board trước khi đổi chỉ số)."""
        if board is not None:
            self._levels[0].apply_to_board(board, safe_cells=safe_cells)
        self._current_index = 0
        return self.current_level


def get_level(level_number):
    """Hàm chuẩn theo bảng ghép code (B1): trả cấu hình của màn level_number (1, 2 hoặc 3).

    Cấu hình trả về gồm đủ: kích thước (20x16), vật cản (0 / 6 / 12 ô),
    vị trí xuất phát, thời gian mỗi bước (180 / 145 / 110 ms) và mốc điểm (50 / 120 / 200).
    """
    return LevelManager().get_level(level_number)
