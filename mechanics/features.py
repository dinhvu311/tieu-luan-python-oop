"""Quản lý hệ thống thức ăn và hiệu ứng đặc biệt cho Snake Adventure."""

from abc import ABC, abstractmethod
import math
import random
import time

from core.objects import Food


class FoodEffect(dict):
    """Gói thông tin hiệu ứng khi rắn ăn mồi (tương thích cả dict['grow'], dict['score'] và thuộc tính)."""

    def __init__(self, kind, score, grow, speed_multiplier=1.0, effect_duration=0.0):
        """Khởi tạo gói hiệu ứng đồng bộ với core/objects.py, core/logic.py và mechanics/rules.py."""
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError("Loại thức ăn (kind) không được để trống.")
        if not isinstance(score, int) or isinstance(score, bool):
            raise TypeError("Điểm thưởng (score) phải là số nguyên.")
        if not isinstance(grow, bool):
            raise TypeError("Cờ tăng độ dài (grow) phải là kiểu bool.")
        if (
            not isinstance(speed_multiplier, (int, float))
            or isinstance(speed_multiplier, bool)
            or not math.isfinite(speed_multiplier)
            or speed_multiplier <= 0
        ):
            raise ValueError("Hệ số tốc độ (speed_multiplier) phải là số hữu hạn dương.")
        if (
            not isinstance(effect_duration, (int, float))
            or isinstance(effect_duration, bool)
            or not math.isfinite(effect_duration)
            or effect_duration < 0
        ):
            raise ValueError("Thời lượng hiệu ứng (effect_duration) phải là số hữu hạn không âm.")

        clean_kind = kind.strip()
        super().__init__(
            kind=clean_kind,
            food_type=clean_kind,
            score=score,
            points=score,
            grow=grow,
            speed_multiplier=float(speed_multiplier),
            effect_duration=float(effect_duration),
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
        """Số điểm cộng thêm khi ăn (đồng bộ với core/objects.py)."""
        return self["score"]

    @property
    def points(self):
        """Bí danh của score."""
        return self["points"]

    @property
    def grow(self):
        """Cờ cho biết rắn có dài thêm 1 đốt hay không (True/False)."""
        return self["grow"]

    @property
    def speed_multiplier(self):
        """Hệ số nhân tốc độ (1.0 là giữ nguyên, < 1.0 là làm chậm)."""
        return self["speed_multiplier"]

    @property
    def effect_duration(self):
        """Thời gian hiệu lực của hiệu ứng tốc độ (giây)."""
        return self["effect_duration"]


class BaseFood(Food, ABC):
    """Lớp trừu tượng kế thừa Food (core/objects.py) mở rộng thời hạn tồn tại và hiệu ứng đa hình."""

    def __init__(self, pos, points=10, grow=True, spawn_time=None, lifetime=None):
        """Khởi tạo thức ăn với tọa độ, điểm thưởng, cờ tăng chiều dài và thời hạn tồn tại."""
        super().__init__(position=pos, score=points, grow=grow, kind=self.food_type)

        current_time = (
            time.monotonic()
            if spawn_time is None
            else self._validate_time(spawn_time, "spawn_time")
        )
        if lifetime is not None:
            lifetime = self._validate_positive_number(lifetime, "lifetime")

        self._spawn_time = current_time
        self._lifetime = lifetime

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
    def _validate_time(value, field_name):
        """Kiểm tra mốc thời gian hợp lệ (số hữu hạn không âm, không phải bool)."""
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"Mốc thời gian ({field_name}) phải là số hữu hạn không âm.")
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
        """Tọa độ (x, y) đồng bộ với interface/game_ui.py (food.pos[0], food.pos[1])."""
        return self._position

    @property
    def points(self):
        """Số điểm cộng thêm khi ăn (bí danh của score)."""
        return self._score

    @property
    def grow(self):
        """Cờ cho biết rắn có dài thêm 1 đốt sau khi ăn hay không."""
        return self._grow

    @property
    def kind(self):
        """Tên loại thức ăn ('normal', 'gold', 'slow') đồng bộ với core/objects.py."""
        return self._kind

    @property
    def type(self):
        """Tên loại thức ăn ('normal', 'gold', 'slow') đồng bộ với interface/game_ui.py."""
        return self._kind

    @property
    def spawn_time(self):
        """Thời điểm thức ăn được sinh ra (tính bằng giây)."""
        return self._spawn_time

    @property
    def lifetime(self):
        """Thời gian tồn tại tối đa trên bàn (giây), hoặc None nếu không hết hạn."""
        return self._lifetime

    @property
    @abstractmethod
    def food_type(self):
        """Tên định danh chuẩn của loại thức ăn ('normal', 'gold', 'slow')."""

    def is_expired(self, now=None):
        """Kiểm tra thức ăn đã hết hạn tồn tại trên bàn chơi hay chưa (không dùng time.sleep)."""
        if self._lifetime is None:
            return False
        current_time = time.monotonic() if now is None else self._validate_time(now, "now")
        return (current_time - self._spawn_time) >= self._lifetime

    def remaining_time(self, now=None):
        """Trả về số giây còn lại trước khi thức ăn biến mất (hoặc None nếu tồn tại vĩnh viễn)."""
        if self._lifetime is None:
            return None
        current_time = time.monotonic() if now is None else self._validate_time(now, "now")
        return max(0.0, self._lifetime - (current_time - self._spawn_time))

    @abstractmethod
    def get_effect(self):
        """Trả về gói thông tin FoodEffect mô tả hiệu ứng riêng của từng loại thức ăn."""

    def apply_effect(self, rule_engine=None, now=None):
        """Trả về thông tin hiệu ứng có khóa 'grow' dạng bool cho move_one_step() trong core/logic.py."""
        effect = self.get_effect()
        if rule_engine is not None and hasattr(rule_engine, "apply_food_effect"):
            rule_engine.apply_food_effect(effect, now=now)
        return effect


class NormalFood(BaseFood):
    """Mồi thường (ưu tiên ghép trước): cộng 10 điểm, tăng chiều dài rắn (grow=True), không hết hạn."""

    DEFAULT_POINTS = 10

    def __init__(self, pos, points=DEFAULT_POINTS, spawn_time=None):
        super().__init__(
            pos=pos,
            points=points,
            grow=True,
            spawn_time=spawn_time,
            lifetime=None,
        )

    @property
    def food_type(self):
        return "normal"

    def get_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            speed_multiplier=1.0,
            effect_duration=0.0,
        )


class GoldenFood(BaseFood):
    """Mồi vàng: cộng 50 điểm, không làm rắn dài thêm (grow=False), hết hạn sau 5 giây."""

    DEFAULT_POINTS = 50
    DEFAULT_LIFETIME = 5.0

    def __init__(self, pos, points=DEFAULT_POINTS, lifetime=DEFAULT_LIFETIME, spawn_time=None):
        super().__init__(
            pos=pos,
            points=points,
            grow=False,
            spawn_time=spawn_time,
            lifetime=lifetime,
        )

    @property
    def food_type(self):
        return "gold"

    def get_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            speed_multiplier=1.0,
            effect_duration=0.0,
        )


# Bí danh tương thích trường hợp module khác gọi tên GoldFood
GoldFood = GoldenFood


class SlowFood(BaseFood):
    """Mồi làm chậm: cộng 5 điểm, không làm rắn dài thêm (grow=False), giảm tốc trong 5 giây."""

    DEFAULT_POINTS = 5
    DEFAULT_SPEED_MULTIPLIER = 0.6
    DEFAULT_EFFECT_DURATION = 5.0

    def __init__(
        self,
        pos,
        points=DEFAULT_POINTS,
        speed_multiplier=DEFAULT_SPEED_MULTIPLIER,
        effect_duration=DEFAULT_EFFECT_DURATION,
        spawn_time=None,
    ):
        speed_val = self._validate_positive_number(speed_multiplier, "speed_multiplier")
        if speed_val >= 1.0:
            raise ValueError("Hệ số giảm tốc (speed_multiplier) của SlowFood phải nhỏ hơn 1.0.")
        duration_val = self._validate_positive_number(effect_duration, "effect_duration")

        super().__init__(
            pos=pos,
            points=points,
            grow=False,
            spawn_time=spawn_time,
            lifetime=None,
        )
        self._speed_multiplier = speed_val
        self._effect_duration = duration_val

    @property
    def food_type(self):
        return "slow"

    @property
    def speed_multiplier(self):
        """Hệ số nhân tốc độ khi đang có hiệu ứng làm chậm (ví dụ 0.6 = còn 60% tốc độ gốc)."""
        return self._speed_multiplier

    @property
    def effect_duration(self):
        """Thời lượng duy trì hiệu ứng giảm tốc (giây)."""
        return self._effect_duration

    def get_effect(self):
        return FoodEffect(
            kind=self.food_type,
            score=self.score,
            grow=self.grow,
            speed_multiplier=self._speed_multiplier,
            effect_duration=self._effect_duration,
        )


def create_food(pos, kind="normal", spawn_time=None):
    """Tạo đối tượng thức ăn theo tên loại ('normal', 'gold', 'slow'); mặc định tạo mồi thường."""
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError("Loại thức ăn (kind) không được để trống.")

    normalized_kind = kind.strip().lower()
    if normalized_kind == "normal":
        return NormalFood(pos=pos, spawn_time=spawn_time)
    if normalized_kind in ("gold", "golden"):
        return GoldenFood(pos=pos, spawn_time=spawn_time)
    if normalized_kind == "slow":
        return SlowFood(pos=pos, spawn_time=spawn_time)

    raise ValueError(f"Loại thức ăn không hợp lệ: {kind!r}. Chỉ nhận 'normal', 'gold' hoặc 'slow'.")


def get_free_positions(board, occupied_positions=None):
    """Lấy danh sách ô trống hợp lệ trên Board (hỗ trợ truyền Snake hoặc danh sách tọa độ)."""
    body_coords = (
        occupied_positions.body
        if hasattr(occupied_positions, "body")
        else occupied_positions
    )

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
            occupied.add(BaseFood._normalize_pos(pos))

    free_cells = []
    for y in range(board.height):
        for x in range(board.width):
            candidate = (x, y)
            if candidate not in occupied and board.is_valid_position(candidate):
                free_cells.append(candidate)

    return free_cells


def spawn_food(board, occupied_positions=None, weights=(70, 20, 10), spawn_time=None, rng=None):
    """Sinh ngẫu nhiên một thức ăn (Thường / Vàng / Làm chậm) tại ô trống hợp lệ; trả về None nếu hết chỗ."""
    if not isinstance(weights, (tuple, list)) or len(weights) != 3:
        raise ValueError("Trọng số xuất hiện (weights) phải gồm đúng 3 giá trị cho (Normal, Golden, Slow).")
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
    food_classes = (NormalFood, GoldenFood, SlowFood)
    chosen_cls = chooser.choices(food_classes, weights=weights, k=1)[0]

    return chosen_cls(pos=chosen_pos, spawn_time=spawn_time)
