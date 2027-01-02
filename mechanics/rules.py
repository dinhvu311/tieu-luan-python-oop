"""Quản lý luật chơi, tính điểm, hiệu ứng tốc độ, va chạm và chuyển màn cho Snake Adventure."""

import math
import time
from mechanics.features import BaseFood, FoodEffect
from mechanics.levels import LevelManager


class GameRules:
    """Bộ luật trung tâm điều phối điểm số, tốc độ, trạng thái thắng/thua và tiến trình qua màn."""

    STATUS_PLAYING = "playing"
    STATUS_PAUSED = "paused"
    STATUS_LEVEL_CLEARED = "level_cleared"
    STATUS_VICTORY = "victory"
    STATUS_GAME_OVER = "game_over"

    VALID_COLLISION_REASONS = ("wall", "obstacle", "self")

    def __init__(self, level_manager=None, auto_advance=True):
        """Khởi tạo bộ luật chơi với LevelManager và chế độ tự động qua màn."""
        if level_manager is None:
            self._level_manager = LevelManager()
        elif isinstance(level_manager, LevelManager):
            self._level_manager = level_manager
        else:
            raise TypeError("Tham số level_manager phải là thể hiện của lớp LevelManager.")

        if not isinstance(auto_advance, bool):
            raise TypeError("Tham số auto_advance phải là kiểu bool.")

        self._auto_advance = auto_advance
        self._board = None
        self._score = 0
        self._foods_eaten = 0
        self._food_stats = {"normal": 0, "golden": 0, "slow": 0}
        self._status = self.STATUS_PLAYING
        self._collision_reason = None
        self._speed_multiplier = 1.0
        self._slow_until = None

    @staticmethod
    def _normalize_pos(pos):
        """Chuẩn hóa tọa độ về tuple (x, y) gồm hai số nguyên (đồng bộ với core/board.py)."""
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
    def _resolve_time(now=None):
        """Trả về mốc thời gian hiện tại bằng time.monotonic() hoặc kiểm tra mốc now truyền vào."""
        if now is None:
            return time.monotonic()
        if (
            not isinstance(now, (int, float))
            or isinstance(now, bool)
            or not math.isfinite(now)
            or now < 0
        ):
            raise ValueError("Mốc thời gian (now) phải là số hữu hạn không âm.")
        return float(now)

    @property
    def score(self):
        """Điểm số hiện tại của người chơi (luôn >= 0)."""
        return self._score

    @property
    def foods_eaten(self):
        """Tổng số thức ăn rắn đã ăn trong ván chơi."""
        return self._foods_eaten

    @property
    def food_stats(self):
        """Bản sao từ điển thống kê số lượng từng loại thức ăn đã ăn."""
        return dict(self._food_stats)

    @property
    def status(self):
        """Trạng thái hiện tại của ván chơi ('playing', 'paused', 'level_cleared', 'victory', 'game_over')."""
        return self._status

    @property
    def collision_reason(self):
        """Lý do va chạm dẫn đến thua cuộc ('wall', 'obstacle', 'self' hoặc None)."""
        return self._collision_reason

    @property
    def auto_advance(self):
        """Cờ cho biết game có tự động nạp màn kế tiếp ngay khi đủ điểm hay không."""
        return self._auto_advance

    @property
    def is_playing(self):
        """Kiểm tra ván chơi có đang diễn ra bình thường hay không."""
        return self._status == self.STATUS_PLAYING

    @property
    def is_paused(self):
        """Kiểm tra ván chơi có đang tạm dừng hay không."""
        return self._status == self.STATUS_PAUSED

    @property
    def is_level_cleared(self):
        """Kiểm tra người chơi vừa hoàn thành màn hiện tại và đang chờ qua màn mới."""
        return self._status == self.STATUS_LEVEL_CLEARED

    @property
    def is_victory(self):
        """Kiểm tra người chơi đã phá đảo toàn bộ các màn chơi hay chưa."""
        return self._status == self.STATUS_VICTORY

    @property
    def is_game_over(self):
        """Kiểm tra người chơi đã thua cuộc hay chưa."""
        return self._status == self.STATUS_GAME_OVER

    @property
    def level_manager(self):
        """Đối tượng quản lý màn chơi hiện tại."""
        return self._level_manager

    @property
    def current_level(self):
        """Đối tượng màn chơi hiện tại."""
        return self._level_manager.current_level

    @property
    def current_level_id(self):
        """Mã số của màn chơi hiện tại (1, 2, 3...)."""
        return self._level_manager.current_level_id

    @property
    def target_score(self):
        """Điểm mục tiêu cần đạt để vượt qua màn hiện tại."""
        return self.current_level.target_score

    def _clear_speed_effect(self):
        """Xóa hiệu ứng thay đổi tốc độ, đưa hệ số tốc độ về mặc định 1.0."""
        self._speed_multiplier = 1.0
        self._slow_until = None

    def start_game(self, level_id=1, board=None, safe_cells=None):
        """Bắt đầu ván mới ở màn level_id, đặt lại điểm số, hiệu ứng và nạp vật cản vào Board."""
        target_board = self._board if board is None else board
        selected = self._level_manager.select_level(level_id, board=target_board, safe_cells=safe_cells)
        self._board = target_board
        self._score = 0
        self._foods_eaten = 0
        self._food_stats = {"normal": 0, "golden": 0, "slow": 0}
        self._status = self.STATUS_PLAYING
        self._collision_reason = None
        self._clear_speed_effect()
        return selected

    def reset(self, board=None, safe_cells=None):
        """Đặt lại toàn bộ ván chơi về màn đầu tiên trong LevelManager."""
        first_level_id = self._level_manager.levels[0].level_id
        return self.start_game(level_id=first_level_id, board=board, safe_cells=safe_cells)

    def pause(self):
        """Tạm dừng ván chơi nếu đang ở trạng thái playing."""
        if self._status == self.STATUS_PLAYING:
            self._status = self.STATUS_PAUSED
            return True
        return False

    def resume(self):
        """Tiếp tục ván chơi nếu đang ở trạng thái paused."""
        if self._status == self.STATUS_PAUSED:
            self._status = self.STATUS_PLAYING
            return True
        return False

    def trigger_game_over(self, reason=None):
        """Chuyển trạng thái ván chơi sang thua cuộc (game_over) kèm lý do va chạm nếu có."""
        if reason is not None and not isinstance(reason, str):
            raise TypeError("Lý do thua cuộc (reason) phải là chuỗi hoặc None.")
        self._status = self.STATUS_GAME_OVER
        self._collision_reason = reason
        self._clear_speed_effect()

    def is_slow_active(self, now=None):
        """Kiểm tra hiệu ứng làm chậm từ SlowFood còn hiệu lực hay không."""
        if self._slow_until is None:
            return False

        current_time = self._resolve_time(now)
        if current_time < self._slow_until:
            return True

        # Tự động khôi phục tốc độ bình thường khi hết thời gian hiệu ứng
        self._clear_speed_effect()
        return False

    def slow_remaining_time(self, now=None):
        """Trả về số giây còn lại của hiệu ứng giảm tốc (0.0 nếu không có hiệu ứng)."""
        if self._slow_until is None:
            return 0.0

        current_time = self._resolve_time(now)
        remaining = self._slow_until - current_time
        if remaining <= 0.0:
            self._clear_speed_effect()
            return 0.0
        return remaining

    def get_current_speed(self, now=None):
        """Tính tốc độ thực tế hiện tại của rắn (số ô/giây) dựa trên màn chơi và hiệu ứng giảm tốc."""
        base = self.current_level.base_speed
        if self.is_slow_active(now=now):
            return max(1.0, base * self._speed_multiplier)
        return base

    def _check_progression(self, board=None, safe_cells=None):
        """Kiểm tra điểm số hiện tại đã đủ qua màn hoặc chiến thắng chung cuộc hay chưa."""
        target_board = self._board if board is None else board
        while self._status == self.STATUS_PLAYING and self._level_manager.should_advance(self._score):
            if self._level_manager.has_next_level:
                if self._auto_advance:
                    if self._level_manager.advance_level(board=target_board, safe_cells=safe_cells):
                        self._clear_speed_effect()
                else:
                    self._status = self.STATUS_LEVEL_CLEARED
                    break
            else:
                self._status = self.STATUS_VICTORY
                break

    def proceed_next_level(self, board=None, safe_cells=None):
        """Chuyển sang màn kế tiếp khi đang ở trạng thái chờ qua màn (level_cleared)."""
        if self._status != self.STATUS_LEVEL_CLEARED:
            return False

        target_board = self._board if board is None else board

        if self._level_manager.advance_level(board=target_board, safe_cells=safe_cells):
            self._board = target_board
            self._status = self.STATUS_PLAYING
            self._clear_speed_effect()
            self._check_progression(board=target_board, safe_cells=safe_cells)
            return True

        self._status = self.STATUS_VICTORY
        return False

    def apply_food_effect(self, effect, board=None, safe_cells=None, now=None):
        """Áp dụng gói hiệu ứng thức ăn (FoodEffect hoặc dict): cộng điểm, thống kê, tốc độ và xét qua màn."""
        if not isinstance(effect, (FoodEffect, dict)) or "points" not in effect:
            raise TypeError("Tham số effect phải là FoodEffect hoặc dict có chứa khóa 'points'.")

        points = effect["points"]
        if not isinstance(points, int) or isinstance(points, bool):
            raise TypeError("Giá trị effect['points'] phải là số nguyên.")

        food_key = effect.get("food_type", "normal")
        if not isinstance(food_key, str) or not food_key.strip():
            raise ValueError("Giá trị food_type không hợp lệ.")
        food_key = food_key.strip()

        speed_multiplier = effect.get("speed_multiplier", 1.0)
        if (
            not isinstance(speed_multiplier, (int, float))
            or isinstance(speed_multiplier, bool)
            or not math.isfinite(speed_multiplier)
            or speed_multiplier <= 0
        ):
            raise ValueError("Hệ số speed_multiplier phải là số hữu hạn dương.")

        effect_duration = effect.get("effect_duration", 0.0)
        if (
            not isinstance(effect_duration, (int, float))
            or isinstance(effect_duration, bool)
            or not math.isfinite(effect_duration)
            or effect_duration < 0
        ):
            raise ValueError("Thời lượng effect_duration phải là số hữu hạn không âm.")

        if self._status != self.STATUS_PLAYING:
            return False

        # Đảm bảo điểm số không bao giờ bị âm
        self._score = max(0, self._score + points)
        self._foods_eaten += 1

        if food_key in self._food_stats:
            self._food_stats[food_key] += 1
        else:
            self._food_stats[food_key] = 1

        # Kích hoạt hoặc gia hạn hiệu ứng giảm tốc nếu thức ăn có thời lượng hiệu ứng > 0
        if float(effect_duration) > 0.0 and float(speed_multiplier) != 1.0:
            current_time = self._resolve_time(now)
            self._speed_multiplier = float(speed_multiplier)
            self._slow_until = current_time + float(effect_duration)

        self._check_progression(board=board, safe_cells=safe_cells)
        return True

    def eat_food(self, food, board=None, safe_cells=None, now=None):
        """Xử lý sự kiện rắn ăn đối tượng thức ăn; trả về FoodEffect hoặc None nếu mồi đã hết hạn."""
        if not isinstance(food, BaseFood):
            raise TypeError("Tham số food phải kế thừa từ lớp BaseFood.")

        if self._status != self.STATUS_PLAYING:
            return None

        if food.is_expired(now=now):
            return None

        effect = food.apply_effect()
        self.apply_food_effect(effect, board=board, safe_cells=safe_cells, now=now)
        return effect

    def apply_step_result(self, collision, eaten_food=None, board=None, safe_cells=None, now=None):
        """Cập nhật luật chơi trực tiếp từ cặp kết quả (collision, eaten_food) của core/logic.move_one_step()."""
        if collision is not None:
            self.trigger_game_over(reason=collision)
            return None

        if eaten_food is not None:
            return self.eat_food(eaten_food, board=board, safe_cells=safe_cells, now=now)

        return None

    def get_collision_reason(self, head_pos, board, body=None, grow=False):
        """Lấy lý do va chạm ('wall', 'obstacle', 'self' hoặc None) đồng bộ trực tiếp với Board.collision_reason()."""
        if hasattr(board, "collision_reason"):
            snake_body = [] if body is None else body
            return board.collision_reason(head_pos, snake_body, grow=grow)

        if not hasattr(board, "is_valid_position"):
            raise TypeError("Đối tượng board phải là thể hiện hợp lệ của lớp Board (core/board.py).")
        if not isinstance(grow, bool):
            raise TypeError("Tham số grow phải là kiểu bool.")

        head = self._normalize_pos(head_pos)
        if hasattr(board, "is_within_bounds") and not board.is_within_bounds(head):
            return "wall"
        if not board.is_valid_position(head):
            return "obstacle"

        if body is not None:
            normalized_body = [self._normalize_pos(segment) for segment in body]
            occupied = normalized_body if grow else normalized_body[:-1]
            if head in occupied:
                return "self"

        return None

    def check_collision(self, head_pos, board, body=None, grow=False):
        """Kiểm tra bước di chuyển vào head_pos có gây va chạm hay không (True/False)."""
        return self.get_collision_reason(head_pos, board, body=body, grow=grow) is not None

    def handle_collision(self, head_pos, board, body=None, grow=False):
        """Kiểm tra va chạm và tự động chuyển sang game_over kèm lý do nếu xảy ra va chạm."""
        reason = self.get_collision_reason(head_pos, board, body=body, grow=grow)
        if reason is not None:
            self.trigger_game_over(reason=reason)
            return True
        return False

    def to_score_record(self, player_name="Player", played_at=""):
        """Chuẩn hóa kết quả ván chơi thành từ điển 4 trường chuẩn để lưu xuống file JSON."""
        if isinstance(player_name, str) and player_name.strip():
            clean_name = player_name.strip()
        else:
            clean_name = "Player"

        safe_score = self._score if self._score >= 0 else 0
        safe_level = self.current_level_id if self.current_level_id >= 1 else 1
        clean_date = played_at.strip() if isinstance(played_at, str) else ""

        return {
            "name": clean_name,
            "score": safe_score,
            "level": safe_level,
            "date": clean_date,
        }
