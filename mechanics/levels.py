"""Quản lý cấu hình màn chơi, độ khó và bố cục chướng ngại vật cho Snake Adventure."""

from abc import ABC, abstractmethod
import math


class BaseLevel(ABC):
    """Lớp trừu tượng biểu diễn một màn chơi với tốc độ, điểm mục tiêu và bố cục vật cản riêng."""

    def __init__(self, level_id, name, base_speed, target_score):
        """Khởi tạo thông số cơ bản của một màn chơi."""
        if not self._is_positive_int(level_id):
            raise ValueError("Mã màn chơi (level_id) phải là số nguyên dương.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tên màn chơi (name) không được để trống.")
        if (
            not isinstance(base_speed, (int, float))
            or isinstance(base_speed, bool)
            or not math.isfinite(base_speed)
            or base_speed <= 0
        ):
            raise ValueError("Tốc độ cơ bản (base_speed) phải là số hữu hạn dương.")
        if not self._is_positive_int(target_score):
            raise ValueError("Điểm mục tiêu (target_score) phải là số nguyên dương.")

        self._level_id = level_id
        self._name = name.strip()
        self._base_speed = float(base_speed)
        self._target_score = target_score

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
        """Mã định danh màn chơi (1, 2, 3...)."""
        return self._level_id

    @property
    def name(self):
        """Tên hiển thị của màn chơi."""
        return self._name

    @property
    def base_speed(self):
        """Tốc độ di chuyển gốc của rắn ở màn này (đơn vị: số ô mỗi giây)."""
        return self._base_speed

    @property
    def target_score(self):
        """Điểm mục tiêu cần đạt để hoàn thành màn chơi."""
        return self._target_score

    @staticmethod
    def default_spawn_safe_zone(width, height):
        """Trả về vùng an toàn mặc định ở giữa bàn để rắn xuất phát không đụng vật cản."""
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
        """Sinh tập tọa độ vật cản thô theo thiết kế riêng của từng màn (lớp con bắt buộc cài đặt)."""

    def build_obstacles(self, width, height, safe_cells=None):
        """Tạo tập tọa độ vật cản hợp lệ trong biên [0, width) x [0, height) và chừa vùng an toàn."""
        if not self._is_positive_int(width) or not self._is_positive_int(height):
            raise ValueError("Chiều rộng (width) và chiều cao (height) phải là số nguyên dương.")

        protected = set(self.default_spawn_safe_zone(width, height))
        if safe_cells is not None:
            cells_iterable = safe_cells.body if hasattr(safe_cells, "body") else safe_cells
            for cell in cells_iterable:
                protected.add(self._normalize_pos(cell))

        valid_obstacles = set()
        for pos in self._generate_raw_obstacles(width, height):
            x, y = self._normalize_pos(pos)
            if 0 <= x < width and 0 <= y < height and (x, y) not in protected:
                valid_obstacles.add((x, y))

        return frozenset(valid_obstacles)

    def apply_to_board(self, board, safe_cells=None):
        """Nạp trực tiếp vật cản của màn chơi này vào đối tượng Board (core/board.py)."""
        if not hasattr(board, "width") or not hasattr(board, "height") or not hasattr(board, "set_obstacles"):
            raise TypeError("Đối tượng board phải là thể hiện hợp lệ của lớp Board (core/board.py).")

        obstacles = self.build_obstacles(board.width, board.height, safe_cells=safe_cells)
        board.set_obstacles(obstacles)
        return obstacles


class Level1Easy(BaseLevel):
    """Màn 1 (Dễ): Tốc độ chậm, 4 cụm tường chữ L ở 4 góc bàn chơi."""

    def __init__(self):
        super().__init__(
            level_id=1,
            name="Màn 1: Khởi Đầu (Dễ)",
            base_speed=7.0,
            target_score=50,
        )

    def _generate_raw_obstacles(self, width, height):
        if width < 8 or height < 8:
            return set()

        obstacles = set()
        margin = 2
        arm = max(2, min(width, height) // 6)

        corners = [
            (margin, margin, 1, 1),
            (width - 1 - margin, margin, -1, 1),
            (margin, height - 1 - margin, 1, -1),
            (width - 1 - margin, height - 1 - margin, -1, -1),
        ]
        for cx, cy, sx, sy in corners:
            for step in range(arm):
                obstacles.add((cx + sx * step, cy))
                obstacles.add((cx, cy + sy * step))

        return obstacles


class Level2Medium(BaseLevel):
    """Màn 2 (Trung bình): Tốc độ vừa, hai dải tường ngang song song có cổng vượt ở giữa."""

    def __init__(self):
        super().__init__(
            level_id=2,
            name="Màn 2: Hành Lang (Trung bình)",
            base_speed=10.0,
            target_score=120,
        )

    def _generate_raw_obstacles(self, width, height):
        if width < 8 or height < 8:
            return set()

        obstacles = set()
        top_y = height // 4
        bottom_y = height - 1 - (height // 4)
        left_x = max(2, width // 6)
        right_x = width - 1 - left_x
        center_x = (width - 1) / 2.0

        for x in range(left_x, right_x + 1):
            # Chừa cổng đi qua đối xứng ở chính giữa mỗi thanh chắn ngang
            if abs(x - center_x) <= 1.5:
                continue
            obstacles.add((x, top_y))
            obstacles.add((x, bottom_y))

        return obstacles


class Level3Hard(BaseLevel):
    """Màn 3 (Khó): Tốc độ cao, kết hợp 4 góc chữ L và hai vách chắn dọc hai bên cánh."""

    def __init__(self):
        super().__init__(
            level_id=3,
            name="Màn 3: Mê Cung Đá (Khó)",
            base_speed=13.0,
            target_score=200,
        )

    def _generate_raw_obstacles(self, width, height):
        if width < 10 or height < 10:
            return Level1Easy()._generate_raw_obstacles(width, height)

        # Kế thừa bố cục 4 góc chữ L và bổ sung thêm tường dọc hai bên cánh
        obstacles = set(Level1Easy()._generate_raw_obstacles(width, height))

        left_wall_x = width // 4
        right_wall_x = width - 1 - (width // 4)
        center_y = (height - 1) / 2.0
        y_start = 2
        y_end = height - 3

        for y in range(y_start, y_end + 1):
            # Chừa lối thông ngang đối xứng ở trục giữa bàn chơi
            if abs(y - center_y) <= 1.5:
                continue
            obstacles.add((left_wall_x, y))
            obstacles.add((right_wall_x, y))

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
        """Tuple các màn chơi hiện có (chỉ đọc, phục vụ hiển thị Menu chọn màn)."""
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

    def get_level(self, level_id):
        """Tìm và trả về màn chơi theo level_id; ném ValueError nếu không hợp lệ hoặc không tồn tại."""
        if not BaseLevel._is_positive_int(level_id):
            raise ValueError("Mã màn chơi (level_id) phải là số nguyên dương (không nhận bool).")
        for lvl in self._levels:
            if lvl.level_id == level_id:
                return lvl
        valid_ids = [lvl.level_id for lvl in self._levels]
        raise ValueError(f"Không tìm thấy màn chơi có level_id={level_id}. Các mã hợp lệ: {valid_ids}.")

    def select_level(self, level_id, board=None, safe_cells=None):
        """Chọn màn theo level_id và tự động nạp vật cản vào Board trước khi cập nhật trạng thái."""
        if not BaseLevel._is_positive_int(level_id):
            raise ValueError("Mã màn chơi (level_id) phải là số nguyên dương (không nhận bool).")
        for idx, lvl in enumerate(self._levels):
            if lvl.level_id == level_id:
                if board is not None:
                    lvl.apply_to_board(board, safe_cells=safe_cells)
                self._current_index = idx
                return lvl

        valid_ids = [lvl.level_id for lvl in self._levels]
        raise ValueError(f"Không tìm thấy màn chơi có level_id={level_id}. Các mã hợp lệ: {valid_ids}.")

    def should_advance(self, current_score):
        """Kiểm tra điểm hiện tại đã đạt mốc qua màn hiện tại hay chưa."""
        if not isinstance(current_score, (int, float)) or isinstance(current_score, bool):
            raise TypeError("Điểm số (current_score) phải là kiểu số.")
        return current_score >= self.current_level.target_score

    def advance_level(self, board=None, safe_cells=None):
        """Chuyển sang màn kế tiếp (nạp vật cản vào Board trước khi đổi chỉ số). Trả về True nếu thành công."""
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
