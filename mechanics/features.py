"""Quản lý lớp trừu tượng Food, 3 loại thức ăn (NormalFood, GoldenFood, SpecialFood) và sinh mồi (B2)."""

from abc import ABC, abstractmethod
import math
import random
import time

from core.objects import Food as _CoreFood

# Tỉ lệ xuất hiện chuẩn theo Excel: Thường 75%, Vàng 15%, Làm chậm 10%
FOOD_SPAWN_WEIGHTS = (75, 15, 10)


class FoodEffect(dict):
    """Gói thông tin hiệu ứng khi rắn ăn thức ăn (truy cập được cả qua khóa dict và thuộc tính)."""

    def __init__(
        self,
        kind,
        score,
        grow,
        step_multiplier=1.0,
        slow_ms=0,
    ):
        """Khởi tạo thông tin điểm, cờ tăng dài và hiệu ứng làm chậm mà không sửa trạng thái ván chơi."""
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError("Loại thức ăn (kind) không được để trống.")
        if not isinstance(score, int) or isinstance(score, bool):
            raise TypeError("Điểm thưởng (score) phải là số nguyên.")
        if not isinstance(grow, bool):
            raise TypeError("Cờ tăng độ dài (grow) phải là kiểu bool.")
        if (
            not isinstance(step_multiplier, (int, float))
            or isinstance(step_multiplier, bool)
            or not math.isfinite(step_multiplier)
            or step_multiplier <= 0
        ):
            raise ValueError("Hệ số thời gian bước (step_multiplier) phải là số hữu hạn dương.")
        if (
            not isinstance(slow_ms, (int, float))
            or isinstance(slow_ms, bool)
            or not math.isfinite(slow_ms)
            or slow_ms < 0
        ):
            raise ValueError("Thời lượng hiệu ứng (slow_ms) phải là số hữu hạn không âm.")

        clean_kind = kind.strip()
        step_scale = float(step_multiplier)
        duration_ms = int(round(slow_ms))

        super().__init__(
            kind=clean_kind,
            food_type=clean_kind,
            score=score,
            points=score,
            grow=grow,
            step_multiplier=step_scale,
            slow_ms=duration_ms,
            effect_duration_ms=duration_ms,
            speed_multiplier=1.0 / step_scale,
            effect_duration=duration_ms / 1000.0,
        )

    @property
    def kind(self):
        """Loại thức ăn ('normal', 'gold', 'slow')."""
        return self["kind"]

    @property
    def food_type(self):
        """Bí danh của kind."""
        return self["food_type"]

    @property
    def score(self):
        """Số điểm cộng thêm khi ăn."""
        return self["score"]

    @property
    def points(self):
        """Bí danh của score."""
        return self["points"]

    @property
    def grow(self):
        """Cờ cho biết rắn có dài thêm 1 ô hay không (True/False)."""
        return self["grow"]

    @property
    def step_multiplier(self):
        """Hệ số nhân thời gian mỗi bước (1.0 là bình thường, 1.5 là chậm đi 1,5 lần)."""
        return self["step_multiplier"]

    @property
    def slow_ms(self):
        """Thời lượng duy trì hiệu ứng làm chậm (đơn vị: mili-giây)."""
        return self["slow_ms"]

    @property
    def speed_multiplier(self):
        """Hệ số vận tốc tương đương (= 1 / step_multiplier, ví dụ 1 / 1.5 ≈ 66.7%)."""
        return self["speed_multiplier"]

    @property
    def effect_duration(self):
        """Thời lượng hiệu ứng tính bằng giây (= slow_ms / 1000)."""
        return self["effect_duration"]


class Food(_CoreFood, ABC):
    """Lớp trừu tượng Food biểu diễn vật phẩm trên bàn chơi, kế thừa core.objects.Food."""

    def __init__(
        self,
        pos,
        points=10,
        grow=True,
        spawn_ms=0,
        lifetime_ms=None,
        spawn_time=None,
    ):
        """Khởi tạo thức ăn với tọa độ, điểm, cờ tăng dài, mốc sinh (ms hoặc giây) và thời hạn."""
        super().__init__(position=pos, score=points, grow=grow, kind=self.food_type)

        self._spawn_ms = self._validate_non_negative_number(spawn_ms, "spawn_ms")
        self._spawn_time = (
            time.monotonic()
            if spawn_time is None
            else self._validate_non_negative_number(spawn_time, "spawn_time")
        )

        if lifetime_ms is not None:
            lifetime_ms = self._validate_positive_number(lifetime_ms, "lifetime_ms")
        self._lifetime_ms = lifetime_ms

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

    @staticmethod
    def _validate_non_negative_number(value, field_name):
        """Kiểm tra mốc thời gian hợp lệ (số hữu hạn không âm, không phải bool)."""
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"Giá trị ({field_name}) phải là số hữu hạn không âm.")
        return float(value)

    @staticmethod
    def _validate_positive_number(value, field_name):
        """Kiểm tra giá trị số hữu hạn dương hợp lệ."""
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValueError(f"Giá trị ({field_name}) phải là số hữu hạn dương.")
        return float(value)

    @property
    def pos(self):
        """Bí danh tọa độ (x, y) tương thích với interface/game_ui.py."""
        return self._position

    @property
    def points(self):
        """Số điểm cộng thêm khi ăn (bí danh của score)."""
        return self._score

    @property
    def grow(self):
        """Cờ cho biết rắn có dài thêm 1 ô sau khi ăn hay không."""
        return self._grow

    @property
    def kind(self):
        """Tên loại thức ăn thống nhất ('normal', 'gold', 'slow')."""
        return self._kind

    @property
    def type(self):
        """Bí danh của kind tương thích với interface/game_ui.py."""
        return self._kind

    @property
    def spawn_ms(self):
        """Thời điểm thức ăn sinh ra theo đồng hồ ván chơi (mili-giây)."""
        return self._spawn_ms

    @property
    def spawn_time(self):
        """Thời điểm thức ăn sinh ra theo đồng hồ monotonic (giây)."""
        return self._spawn_time

    @property
    def lifetime_ms(self):
        """Thời hạn tồn tại trên bàn chơi (mili-giây), hoặc None nếu không hết hạn."""
        return self._lifetime_ms

    @property
    def lifetime(self):
        """Thời hạn tồn tại tính bằng giây (hoặc None nếu không hết hạn)."""
        if self._lifetime_ms is None:
            return None
        return self._lifetime_ms / 1000.0

    @property
    @abstractmethod
    def food_type(self):
        """Tên định danh chuẩn của loại thức ăn ('normal', 'gold', 'slow')."""

    def is_expired(self, game_ms=None, now=None):
        """Kiểm tra thức ăn đã hết hạn hay chưa (hỗ trợ cả game_ms theo ms lẫn now theo giây)."""
        if self._lifetime_ms is None:
            return False

        if now is not None:
            current_sec = self._validate_non_negative_number(now, "now")
            return (current_sec - self._spawn_time) >= (self._lifetime_ms / 1000.0)

        if game_ms is not None:
            current_ms = self._validate_non_negative_number(game_ms, "game_ms")
            return (current_ms - self._spawn_ms) >= self._lifetime_ms

        return (time.monotonic() - self._spawn_time) >= (self._lifetime_ms / 1000.0)

    def remaining_ms(self, game_ms):
        """Trả về số mili-giây còn lại trước khi biến mất (hoặc None nếu không giới hạn)."""
        if self._lifetime_ms is None:
            return None
        current_ms = self._validate_non_negative_number(game_ms, "game_ms")
        return max(0.0, self._lifetime_ms - (current_ms - self._spawn_ms))

    def remaining_time(self, now=None):
        """Trả về số giây còn lại trước khi biến mất (hoặc None nếu không giới hạn)."""
        if self._lifetime_ms is None:
            return None
        current_sec = time.monotonic() if now is None else self._validate_non_negative_number(now, "now")
        return max(0.0, (self._lifetime_ms / 1000.0) - (current_sec - self._spawn_time))

    @abstractmethod
    def apply_effect(self):
        """Trả về gói FoodEffect mô tả điểm, cờ grow và tác dụng làm chậm (giữ nguyên trạng thái ván)."""

    def get_effect(self):
        """Bí danh của apply_effect()."""
        return self.apply_effect()


# Bí danh tương thích ngược cho các module import BaseFood
BaseFood = Food


class NormalFood(Food):
    """Thức ăn thường: +10 điểm, dài thêm 1 ô (grow=True), không hết hạn."""

    DEFAULT_POINTS = 10

    def __init__(self, pos, points=DEFAULT_POINTS, spawn_ms=0, spawn_time=None):
        super().__init__(
            pos=pos,
            points=points,
            grow=True,
            spawn_ms=spawn_ms,
            lifetime_ms=None,
            spawn_time=spawn_time,
        )

    @property
    def food_type(self):
        return "normal"

    def apply_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            step_multiplier=1.0,
            slow_ms=0,
        )


class GoldenFood(Food):
    """Thức ăn vàng: +50 điểm, không dài thêm (grow=False), hết hạn đúng mốc 5.000 ms (5 giây)."""

    DEFAULT_POINTS = 50
    DEFAULT_LIFETIME_MS = 5000

    def __init__(
        self,
        pos,
        points=DEFAULT_POINTS,
        lifetime_ms=DEFAULT_LIFETIME_MS,
        spawn_ms=0,
        spawn_time=None,
    ):
        super().__init__(
            pos=pos,
            points=points,
            grow=False,
            spawn_ms=spawn_ms,
            lifetime_ms=lifetime_ms,
            spawn_time=spawn_time,
        )

    @property
    def food_type(self):
        return "gold"

    def apply_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            step_multiplier=1.0,
            slow_ms=0,
        )


# Bí danh tương thích
GoldFood = GoldenFood


class SpecialFood(Food):
    """Thức ăn làm chậm: 0 điểm (không đổi điểm), không dài thêm, tăng thời gian bước x1,5 (~66,7% tốc độ) trong 5 giây."""

    DEFAULT_POINTS = 0
    DEFAULT_STEP_MULTIPLIER = 1.5
    DEFAULT_SLOW_MS = 5000

    def __init__(
        self,
        pos,
        points=DEFAULT_POINTS,
        step_multiplier=DEFAULT_STEP_MULTIPLIER,
        slow_ms=DEFAULT_SLOW_MS,
        spawn_ms=0,
        spawn_time=None,
    ):
        step_scale = self._validate_positive_number(step_multiplier, "step_multiplier")
        if step_scale <= 1.0:
            raise ValueError("Hệ số làm chậm (step_multiplier) của SpecialFood phải lớn hơn 1.0 (ví dụ 1.5).")
        duration_ms = self._validate_positive_number(slow_ms, "slow_ms")

        super().__init__(
            pos=pos,
            points=points,
            grow=False,
            spawn_ms=spawn_ms,
            lifetime_ms=None,
            spawn_time=spawn_time,
        )
        self._step_multiplier = step_scale
        self._slow_ms = int(round(duration_ms))

    @property
    def food_type(self):
        return "slow"

    @property
    def step_multiplier(self):
        """Hệ số nhân thời gian mỗi bước khi hiệu ứng đang kích hoạt (mặc định 1.5)."""
        return self._step_multiplier

    @property
    def speed_multiplier(self):
        """Hệ số tốc độ tương đương (= 1 / 1.5 ≈ 66.7%)."""
        return 1.0 / self._step_multiplier

    @property
    def slow_ms(self):
        """Thời gian duy trì hiệu ứng làm chậm (mặc định 5000 ms)."""
        return self._slow_ms

    @property
    def effect_duration(self):
        """Thời gian duy trì hiệu ứng tính bằng giây (mặc định 5.0 giây)."""
        return self._slow_ms / 1000.0

    def apply_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            step_multiplier=self._step_multiplier,
            slow_ms=self._slow_ms,
        )


# Bí danh tương thích cho cách gọi SlowFood
SlowFood = SpecialFood


def create_food(pos, kind="normal", spawn_ms=0, spawn_time=None):
    """Tạo đối tượng thức ăn theo loại ('normal', 'gold', 'slow'/'special'); mặc định tạo NormalFood."""
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError("Loại thức ăn (kind) không được để trống.")

    normalized_kind = kind.strip().lower()
    if normalized_kind == "normal":
        return NormalFood(pos=pos, spawn_ms=spawn_ms, spawn_time=spawn_time)
    if normalized_kind in ("gold", "golden"):
        return GoldenFood(pos=pos, spawn_ms=spawn_ms, spawn_time=spawn_time)
    if normalized_kind in ("slow", "special"):
        return SpecialFood(pos=pos, spawn_ms=spawn_ms, spawn_time=spawn_time)

    raise ValueError(
        f"Loại thức ăn không hợp lệ: {kind!r}. Chỉ nhận 'normal', 'gold' hoặc 'slow'/'special'."
    )


def get_free_positions(board, occupied_positions=None):
    """Lấy danh sách ô trống hợp lệ trên Board (hỗ trợ truyền Snake hoặc danh sách tọa độ)."""
    body_coords = occupied_positions.body if hasattr(occupied_positions, "body") else occupied_positions

    if hasattr(board, "free_cells"):
        return list(board.free_cells(body_coords))

    if (
        not hasattr(board, "width")
        or not hasattr(board, "height")
        or not hasattr(board, "is_valid_position")
    ):
        raise TypeError("Đối tượng board phải là thể hiện hợp lệ của lớp Board (core/board.py).")

    occupied = set()
    if body_coords is not None:
        for pos in body_coords:
            occupied.add(Food._normalize_pos(pos))

    free_cells = []
    for y in range(board.height):
        for x in range(board.width):
            candidate = (x, y)
            if candidate not in occupied and board.is_valid_position(candidate):
                free_cells.append(candidate)

    return free_cells


def spawn_food(
    board,
    occupied_positions=None,
    weights=FOOD_SPAWN_WEIGHTS,
    spawn_time=None,
    spawn_ms=0,
    rng=None,
):
    """Sinh ngẫu nhiên một thức ăn tại ô trống theo đúng tỉ lệ Excel 75% thường / 15% vàng / 10% chậm."""
    if not isinstance(weights, (tuple, list)) or len(weights) != 3:
        raise ValueError("Trọng số xuất hiện (weights) phải gồm đúng 3 giá trị cho (Normal, Gold, Slow).")
    total_weight = 0.0
    for w in weights:
        if not isinstance(w, (int, float)) or isinstance(w, bool) or not math.isfinite(w) or w < 0:
            raise ValueError("Các trọng số trong weights phải là số hữu hạn không âm.")
        total_weight += w
    if total_weight <= 0:
        raise ValueError("Tổng các trọng số trong weights phải lớn hơn 0.")

    free_cells = get_free_positions(board, occupied_positions=occupied_positions)
    if not free_cells:
        return None

    chooser = random if rng is None else rng
    chosen_pos = chooser.choice(free_cells)
    food_classes = (NormalFood, GoldenFood, SpecialFood)
    chosen_cls = chooser.choices(food_classes, weights=weights, k=1)[0]

    return chosen_cls(pos=chosen_pos, spawn_ms=spawn_ms, spawn_time=spawn_time)
    
