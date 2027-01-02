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
    STATUS_VICTORY = "victory"                          # Đạt >= 200 điểm ở màn 3 (hiện YOU WIN)
    STATUS_WAITING_SAFE_DIR = "waiting_safe_direction"  # Đang đứng yên chờ chọn hướng an toàn
    STATUS_TRAPPED = "trapped"                          # Kẹt cả 4 hướng khi chơi tiếp ở màn 3
    STATUS_FULL_VICTORY = "full_victory"                # Kín bàn không còn chỗ đặt vừa rắn -> thắng hẳn
    STATUS_GAME_OVER = "game_over"

    VALID_COLLISION_REASONS = ("wall", "obstacle", "self")

    DIRECTIONS = {
        "UP": (0, -1),
        "DOWN": (0, 1),
        "LEFT": (-1, 0),
        "RIGHT": (1, 0),
    }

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
        self._is_practice = False
        self._has_triggered_win = False
        self._level_just_changed = False

        self._board = None
        self._score = 0
        self._foods_eaten = 0
        self._food_stats = {"normal": 0, "golden": 0, "slow": 0}
        self._status = self.STATUS_PLAYING
        self._collision_reason = None

        self._speed_multiplier = 1.0
        self._slow_until = None
        self._frozen_slow_remaining = None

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
        """Trạng thái hiện tại của ván chơi."""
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
    def is_practice(self):
        """Cờ cho biết ván chơi hiện tại có đang ở chế độ Luyện tập hay không."""
        return self._is_practice

    @property
    def level_just_changed(self):
        """Cờ báo hiệu vừa chuyển sang màn mới (để reset vị trí rắn và sinh mồi mới)."""
        return self._level_just_changed

    def consume_level_changed_flag(self):
        """Đọc và đặt lại cờ báo vừa chuyển màn về False."""
        changed = self._level_just_changed
        self._level_just_changed = False
        return changed

    @property
    def is_playing(self):
        """Kiểm tra ván chơi có đang diễn ra bình thường hay không."""
        return self._status == self.STATUS_PLAYING

    @property
    def is_paused(self):
        """Kiểm tra ván chơi có đang tạm dừng hay không."""
        return self._status == self.STATUS_PAUSED

    @property
    def is_waiting_safe_direction(self):
        """Kiểm tra rắn và đồng hồ có đang đứng yên chờ chọn hướng an toàn không."""
        return self._status == self.STATUS_WAITING_SAFE_DIR

    @property
    def is_trapped(self):
        """Kiểm tra rắn có đang bị kẹt 4 hướng khi chơi tiếp ở màn 3 không."""
        return self._status == self.STATUS_TRAPPED

    @property
    def is_level_cleared(self):
        """Kiểm tra người chơi vừa hoàn thành màn hiện tại và đang chờ qua màn mới."""
        return self._status == self.STATUS_LEVEL_CLEARED

    @property
    def is_victory(self):
        """Kiểm tra người chơi đã chạm mốc YOU WIN (>= 200 điểm màn 3) hay chưa."""
        return self._status == self.STATUS_VICTORY

    @property
    def is_full_victory(self):
        """Kiểm tra người chơi đã thắng hẳn do kín bàn hay chưa."""
        return self._status == self.STATUS_FULL_VICTORY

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
        self._frozen_slow_remaining = None

    def _freeze_timers(self, now=None):
        """Đóng băng đồng hồ hiệu ứng tốc độ, giữ nguyên thời gian còn lại."""
        if self._frozen_slow_remaining is not None:
            return
        if self._slow_until is not None:
            current_time = self._resolve_time(now)
            remaining = max(0.0, self._slow_until - current_time)
            if remaining > 0.0:
                self._frozen_slow_remaining = remaining
                self._slow_until = None
            else:
                self._clear_speed_effect()

    def _unfreeze_timers(self, now=None):
        """Mở khóa đồng hồ hiệu ứng tốc độ tiếp tục đếm ngược từ phần thời gian đã giữ lại."""
        if self._frozen_slow_remaining is not None:
            if self._frozen_slow_remaining > 0.0:
                current_time = self._resolve_time(now)
                self._slow_until = current_time + self._frozen_slow_remaining
            else:
                self._clear_speed_effect()
            self._frozen_slow_remaining = None

    def start_game(self, level_id=1, board=None, safe_cells=None, is_practice=False):
        """Bắt đầu ván mới. Chế độ chính thức luôn bắt đầu từ màn 1; luyện tập chọn màn 1/2/3."""
        if not isinstance(is_practice, bool):
            raise TypeError("Tham số is_practice phải là kiểu bool.")

        self._is_practice = is_practice
        actual_level_id = level_id if is_practice else 1

        target_board = self._board if board is None else board
        selected = self._level_manager.select_level(actual_level_id, board=target_board, safe_cells=safe_cells)
        self._board = target_board
        self._score = 0
        self._foods_eaten = 0
        self._food_stats = {"normal": 0, "golden": 0, "slow": 0}
        self._status = self.STATUS_PLAYING
        self._collision_reason = None
        self._has_triggered_win = False
        self._level_just_changed = False
        self._clear_speed_effect()
        return selected

    def reset(self, board=None, safe_cells=None, is_practice=False, level_id=1):
        """Đặt lại ván chơi theo chế độ chính thức (màn 1) hoặc luyện tập (màn chỉ định)."""
        return self.start_game(
            level_id=level_id,
            board=board,
            safe_cells=safe_cells,
            is_practice=is_practice,
        )

    def pause(self, now=None):
        """Tạm dừng ván chơi và đóng băng đồng hồ hiệu ứng nếu đang playing."""
        if self._status == self.STATUS_PLAYING:
            self._freeze_timers(now=now)
            self._status = self.STATUS_PAUSED
            return True
        return False

    def resume(self, now=None):
        """Tiếp tục ván chơi nếu đang ở trạng thái paused."""
        if self._status == self.STATUS_PAUSED:
            self._unfreeze_timers(now=now)
            self._status = self.STATUS_PLAYING
            return True
        return False

    def trigger_game_over(self, reason=None):
        """Chuyển trạng thái ván chơi sang thua cuộc (game_over) kèm lý do va chạm nếu có."""
        if reason is not None and not isinstance(reason, str):
