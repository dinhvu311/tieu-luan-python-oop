"""Điều phối màn hình, sự kiện và luật chơi Snake Adventure."""
from collections import deque
import time
import pygame

from core.board import Board
from core.objects import Snake, UP, DOWN, LEFT, RIGHT
from core.logic import move_one_step
from mechanics.features import spawn_food
from mechanics.rules import GameRules
from interface import game_ui as ui
from interface import score_manager

BOARD_WIDTH, BOARD_HEIGHT = 20, 16
STEP_INTERVALS = {1: 0.180, 2: 0.145, 3: 0.110}
KEY_DIRECTIONS = {
    pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
}
WASD_SCANCODE_DIRECTIONS = {
    pygame.KSCAN_W: UP,
    pygame.KSCAN_A: LEFT,
    pygame.KSCAN_S: DOWN,
    pygame.KSCAN_D: RIGHT,
}
BG, PANEL = (4, 18, 14), (7, 35, 25)
GREEN, WHITE, MUTED, YELLOW, RED = (55, 255, 105), (240, 255, 245), (150, 190, 165), (255, 215, 0), (255, 65, 75)


class GameController:
    """Điều phối game; các màn/nút mới được vẽ tại đây để tương thích UI cũ."""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Adventure")
        self.screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
        self.clock = pygame.time.Clock()
        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)
        self.rules = GameRules(auto_advance=True)
        self.snake = self.food = None
        self.score = self.best_score = 0
        self.paused, self.running = False, True
        self.state, self.mode, self.selected_level = "menu", "official", 1
        self.pending_directions = deque(maxlen=1)
        self.step_interval, self.accumulator = STEP_INTERVALS[1], 0.0
        self.pause_started = self.started_at = None
        self.elapsed_seconds = 0
        self._score_saved = False
        self._continued_after_victory = False
        self._no_placement_win = False
        self._menu_buttons, self._level_buttons = {}, {}
        self._result_buttons, self._choice_buttons = {}, {}
        self._load_best_score()

    # ---------- UI helpers ----------
    @staticmethod
    def _font(size, bold=False):
        return pygame.font.SysFont("arial", size, bold=bold)

    def _text(self, value, size, color, center, bold=False):
        surf = self._font(size, bold).render(str(value), True, color)
        self.screen.blit(surf, surf.get_rect(center=center))

    def _button(self, rect, label, mouse, primary=False):
        hover = rect.collidepoint(mouse)
        fill = (10, 155, 65) if hover and primary else ((12, 65, 43) if hover else (5, 125, 49) if primary else PANEL)
        pygame.draw.rect(self.screen, GREEN if primary or hover else (16, 115, 61), rect, border_radius=12)
        pygame.draw.rect(self.screen, fill, rect.inflate(-4, -4), border_radius=10)
        self._text(label, 18, WHITE, rect.center, True)

    def _draw_menu(self, mouse):
        self.screen.fill(BG)
        self._text("SNAKE ADVENTURE", 52, GREEN, (ui.WIDTH // 2, 125), True)
        self._text("CHON CHE DO CHOI", 20, MUTED, (ui.WIDTH // 2, 185))
        labels = [("official", "CHOI CHINH THUC"), ("practice", "LUYEN TAP"),
                  ("scores", "BANG DIEM"), ("help", "HUONG DAN"), ("quit", "THOAT")]
        self._menu_buttons = {}
        for i, (key, label) in enumerate(labels):
            rect = pygame.Rect(ui.WIDTH // 2 - 175, 220 + i * 76, 350, 58)
            self._menu_buttons[key] = rect
            self._button(rect, label, mouse, key == "official")

    def _draw_level_select(self, mouse):
        self.screen.fill(BG)
        self._text("CHON CAP DO LUYEN TAP", 40, GREEN, (ui.WIDTH // 2, 120), True)
        self._text("Luyen tap khong tu dong chuyen man", 18, MUTED, (ui.WIDTH // 2, 170))
        self._level_buttons = {}
        for level, label in ((1, "MAN 1 - DE"), (2, "MAN 2 - TRUNG BINH"), (3, "MAN 3 - KHO")):
            rect = pygame.Rect(ui.WIDTH // 2 - 210, 210 + (level - 1) * 88, 420, 60)
            self._level_buttons[level] = rect
            self._button(rect, label, mouse, level == 1)
        back = pygame.Rect(ui.WIDTH // 2 - 100, 500, 200, 48)
        self._level_buttons["home"] = back
        self._button(back, "QUAY LAI", mouse)

    def _can_continue_after_victory(self):
        return (
            self.state == "victory"
            and self.mode == "official"
            and not self._no_placement_win
            and not self._continued_after_victory
        )

    def _draw_board_side_panel(
        self, mouse, title, lines, actions=(), *, title_color=GREEN, title_size=30
    ):
        board = ui.BOARD_RECT
        left = board.right + 24
        panel = pygame.Rect(left, board.top, ui.WIDTH - left - 24, board.height)
        background = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(background, (12, 43, 32, 214), background.get_rect(), border_radius=16)
        pygame.draw.rect(background, (29, 95, 68, 255), background.get_rect(), width=2, border_radius=16)
        self.screen.blit(background, panel.topleft)

        self._text(title, title_size, title_color, (panel.centerx, panel.top + 55), True)
        for index, (line, color) in enumerate(lines):
            self._text(line, 19, color, (panel.centerx, panel.top + 111 + index * 30))

        buttons = {}
        for index, (key, label, primary) in enumerate(actions):
            rect = pygame.Rect(panel.left + 24, panel.top + 187 + index * 57, panel.width - 48, 48)
            buttons[key] = rect
            self._button(rect, label, mouse, primary)
        return buttons

    def _draw_result(self, mouse):
        if self._can_continue_after_victory():
            self._result_buttons = self._draw_board_side_panel(
                mouse,
                "YOU WIN",
                ((f"KY LUC: {self.best_score}", YELLOW),),
                (("continue", "CHOI TIEP", True), ("save", "DUNG VA LUU DIEM", False)),
                title_size=44,
            )
            return

        self.screen.fill(BG)
        victory = self.state == "victory"
        self._text("YOU WIN" if victory else "GAME OVER", 58, GREEN if victory else RED,
                   (ui.WIDTH // 2, 145), True)
        self._text(f"DIEM CUA BAN: {self.score}", 27, WHITE, (ui.WIDTH // 2, 225), True)
        self._text(f"KY LUC: {self.best_score}", 22, YELLOW, (ui.WIDTH // 2, 270), True)
        self._result_buttons = {}
        entries = [("replay", "CHOI LAI"), ("home", "TRANG CHU")]
        rects = [pygame.Rect(ui.WIDTH // 2 - 215, 365, 195, 58),
                 pygame.Rect(ui.WIDTH // 2 + 20, 365, 195, 58)]
        for (key, label), rect in zip(entries, rects):
            self._result_buttons[key] = rect
            self._button(rect, label, mouse, key == "replay")

    def _draw_resume_choice(self, mouse):
        if self.state == "resume_direction":
            self._choice_buttons = self._draw_board_side_panel(
                mouse,
                "CHON HUONG AN TOAN",
                (("Dung phim mui ten hoac WASD", WHITE), ("Ran dang dung yen", MUTED)),
                title_size=26,
            )
        else:
            self._choice_buttons = self._draw_board_side_panel(
                mouse,
                "RAN DANG KET",
                (("Khong co huong di an toan", WHITE),),
                (("relocate", "DOI RAN VE VUNG AN TOAN", True), ("save", "DUNG VA LUU DIEM", False)),
                title_color=RED,
            )

    # ---------- score ----------
    def _load_best_score(self):
        try:
            self.best_score = int(score_manager.lay_ky_luc())
        except (AttributeError, TypeError, ValueError, OSError):
            self.best_score = 0

    def _save_score_once(self):
        # Điểm luyện tập không được ghi vào bảng thành tích.
        if getattr(self, "mode", "official") != "official" or getattr(self, "_score_saved", False):
            return
        self._score_saved = True
        try:
            value = score_manager.cap_nhat_diem("Player", int(self.score))
            self.best_score = max(self.best_score, int(value or 0))
        except (AttributeError, TypeError, ValueError, OSError):
            self.best_score = max(self.best_score, int(self.score))

    # ---------- game setup ----------
    def start_game(self, level_id=1, mode="official"):
        self.mode = mode
        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)
        self.snake = Snake(start_pos=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2), length=3)
        self.rules = GameRules(auto_advance=(mode == "official"))
        self.rules.start_game(level_id=level_id, board=self.board, safe_cells=self.snake.body)
        self.score = 0
        self.paused = False
        self.pause_started = None
        self.pending_directions.clear()
        self.accumulator = 0.0
        self._score_saved = False
        self._continued_after_victory = False
        self._no_placement_win = False
        self.selected_level = level_id
        self.started_at = time.monotonic()
        self.elapsed_seconds = 0
        self.state = "playing"
        self._update_step_interval()
        self.spawn_new_food()

    def spawn_new_food(self):
        """Sinh thức ăn; nếu bàn không còn ô trống thì kết thúc bằng chiến thắng."""
        self.food = spawn_food(self.board, occupied_positions=self.snake.body,
                               weights=(75, 15, 10), spawn_time=time.monotonic())
        if self.food is None:
            self._no_placement_win = True
            self._save_score_once()
            self.state = "victory"
            self.paused = True
            self.pause_started = time.monotonic()

    def _expire_food_if_needed(self, now):
        if self.food is None:
            self.spawn_new_food()
        elif callable(getattr(self.food, "is_expired", None)) and self.food.is_expired(now=now):
            self.spawn_new_food()

    # ---------- movement / pause ----------
    @staticmethod
    def _opposite(direction):
        return (-direction[0], -direction[1])

    def queue_direction(self, direction):
        if self.snake is None:
            return
        # Chỉ nhận lệnh rẽ đầu tiên trong một nhịp; phím bấm tiếp theo
        # không được ghi đè hướng hợp lệ đang chờ.
        if self.pending_directions:
            return
        current = self.snake.direction
        if direction in (current, self._opposite(current)):
            return
        self.pending_directions.append(direction)

    def _shift_timers(self, paused_for):
        if self.food is not None and hasattr(self.food, "_spawn_time"):
            self.food._spawn_time += paused_for
        slow_until = getattr(self.rules, "_slow_until", None)
        if slow_until is not None:
            self.rules._slow_until = slow_until + paused_for
        if self.started_at is not None:
            self.started_at += paused_for

    def set_pause(self, should_pause=None):
        value = not self.paused if should_pause is None else bool(should_pause)
        if value == self.paused:
            return
        now = time.monotonic()
        if value:
            self.paused, self.pause_started = True, now
            self.accumulator = 0.0
            self.rules.pause()
        else:
            duration = max(0.0, now - self.pause_started) if self.pause_started else 0.0
            self._shift_timers(duration)
            self.pause_started = None
            self.paused = False
            self.accumulator = 0.0
            self.rules.resume()
            self._update_step_interval()

    def _return_home(self):
        if self.paused:
            self.set_pause(False)
        self.pending_directions.clear()
        self.state = "menu"

    # ---------- continue / safe relocation ----------
    def _safe_directions(self):
        result, head = [], self.snake.body[0]
        for direction in (UP, DOWN, LEFT, RIGHT):
            if direction == self._opposite(self.snake.direction):
                continue
            nxt = (head[0] + direction[0], head[1] + direction[1])
            if self.board.collision_reason(nxt, self.snake.body, grow=False) is None:
                result.append(direction)
        return result

    def _continue_after_victory(self):
        # pause_started đã được ghi tại thời điểm YOU WIN xuất hiện. Giữ nguyên
        # mốc này để thời gian mồi vàng/hiệu ứng được đóng băng xuyên suốt màn YOU WIN.
        self.paused = True
        if self.pause_started is None:
            self.pause_started = time.monotonic()
        self.accumulator = 0.0
        self.state = "resume_direction" if self._safe_directions() else "stuck_choice"

    def _try_resume(self, direction):
        if direction not in self._safe_directions():
            return
        self.snake.change_direction(direction)
        duration = max(0.0, time.monotonic() - self.pause_started) if self.pause_started else 0.0
        self._shift_timers(duration)
        self.pause_started = None
        self.paused = False
        self.pending_directions.clear()
        # Rules đặt victory khi score >= 200; sau lựa chọn chơi tiếp, cho phép màn 3 chạy tiếp.
        self.rules._status = self.rules.STATUS_PLAYING
        self._continued_after_victory = True
        self.state = "playing"
        self.accumulator = 0.0
        self._update_step_interval()

    def _relocate_snake(self):
        """Tìm vị trí thẳng đủ chiều dài; chỉ di chuyển khi toàn thân nằm trong vùng hợp lệ."""
        length, obstacles = len(self.snake.body), set(self.board.obstacles)
        current = tuple(self.snake.body)
        # Không đặt bất kỳ đốt rắn nào đè lên thức ăn đang tồn tại.
        food_position = None
        if self.food is not None:
            raw_food_position = getattr(
                self.food, "pos", getattr(self.food, "position", None)
            )
            if raw_food_position is not None:
                food_position = tuple(raw_food_position)
        candidates = []
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                for direction in (RIGHT, LEFT, DOWN, UP):
                    body = [(x - i * direction[0], y - i * direction[1]) for i in range(length)]
                    if all(
                        0 <= bx < BOARD_WIDTH
                        and 0 <= by < BOARD_HEIGHT
                        and (bx, by) not in obstacles
                        and (bx, by) != food_position
                        for bx, by in body
                    ):
                        candidates.append((body, direction))
        if not candidates:
            self._save_score_once()
            self._no_placement_win = True
            self.state = "victory"
            return False
        body, direction = next(((b, d) for b, d in candidates if tuple(b) != current), candidates[0])
        # Dựng lại Snake bằng constructor để tránh lỗi khi body/direction bị
        # quản lý qua thuộc tính hoặc setter trong phiên bản core khác.
        self.snake = Snake(body=list(body), direction=direction)
        self.pending_directions.clear()
        self.paused = True
        # Giữ nguyên mốc đóng băng từ lúc YOU WIN; không khởi động lại bộ đếm
        # khi người chơi chọn dời rắn.
        if self.pause_started is None:
            self.pause_started = time.monotonic()
        self.state = "resume_direction"
        return True

    # ---------- events ----------
    @staticmethod
    def _direction_from_keydown(event):
        """Ưu tiên vị trí phím WASD, rồi tra mã phím như trước."""
        return WASD_SCANCODE_DIRECTIONS.get(
            getattr(event, "scancode", None), KEY_DIRECTIONS.get(event.key)
        )

    def handle_event(self, event, mouse):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.state == "menu" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._menu_buttons.items():
                if rect.collidepoint(mouse):
                    if key == "official": self.start_game(1, "official")
                    elif key == "practice": self.state = "level_select"
                    elif key == "scores": self.state = "scores"
                    elif key == "help": self.state = "instructions"
                    elif key == "quit": self.running = False
                    break
            return
        if self.state == "level_select" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._level_buttons.items():
                if rect.collidepoint(mouse):
                    if key in (1, 2, 3): self.start_game(key, "practice")
                    elif key == "home": self.state = "menu"
                    break
            return
        if self.state in ("scores", "instructions"):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                fn = getattr(ui, "scores_action" if self.state == "scores" else "instructions_action", None)
                if callable(fn) and fn(mouse) == "home": self.state = "menu"
            return
        if self.state in ("victory", "game_over") and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._result_buttons.items():
                if rect.collidepoint(mouse):
                    if key == "save": self._save_score_once(); self.state = "menu"
                    elif key == "continue": self._continue_after_victory()
                    elif key == "replay": self.start_game(self.selected_level, self.mode)
                    elif key == "home":
                        if self.state == "game_over": self._save_score_once()
                        self.state = "menu"
                    break
            return
        if self.state == "stuck_choice" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._choice_buttons.items():
                if rect.collidepoint(mouse):
                    if key == "save": self._save_score_once(); self.state = "menu"
                    elif key == "relocate": self._relocate_snake()
                    break
            return
        if self.state == "resume_direction":
            if event.type == pygame.KEYDOWN:
                direction = self._direction_from_keydown(event)
                if direction is not None:
                    self._try_resume(direction)
            return
        if self.state == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p): self.set_pause()
                elif not self.paused:
                    direction = self._direction_from_keydown(event)
                    if direction is not None:
                        self.queue_direction(direction)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                fn = getattr(ui, "pause_action" if self.paused else "game_action", None)
                action = fn(mouse) if self.paused and callable(fn) else fn(mouse, self.paused) if callable(fn) else None
                if action == "resume": self.set_pause(False)
                elif action == "pause": self.set_pause(True)
                elif action == "home": self._return_home()

    # ---------- update ----------
    def _update_step_interval(self):
        now = time.monotonic()
        level = int(getattr(self.rules, "current_level_id", 1) or 1)
        base_interval = STEP_INTERVALS.get(level, STEP_INTERVALS[1])
        try:
            speed = float(self.rules.get_current_speed(now=now))
            base = float(self.rules.current_level.base_speed)
        except (AttributeError, TypeError, ValueError):
            self.step_interval = base_interval
            return
        self.step_interval = base_interval / (speed / base) if speed > 0 and base > 0 else base_interval

    def _reset_snake_for_next_level(self):
        """Đặt lại vị trí rắn khi qua màn và giữ số đốt đã tích lũy."""
        self.pending_directions.clear()
        self.accumulator = 0.0
        level = self.rules.current_level
        width, height = self.board.width, self.board.height
        obstacles = level.build_obstacles(width, height)
        free_cells = set(Board(width, height, obstacles=obstacles).free_cells())
        start_x, start_y = level.start_pos
        head_positions = sorted(
            free_cells,
            key=lambda cell: (abs(cell[0] - start_x) + abs(cell[1] - start_y), cell[1], cell[0]),
        )
        directions = (level.start_direction,) + tuple(
            direction for direction in (RIGHT, LEFT, UP, DOWN)
            if direction != level.start_direction
        )
        length = len(self.snake)
        for x, y in head_positions:
            for dx, dy in directions:
                if (x + dx, y + dy) not in free_cells:
                    continue
                body = [(x - i * dx, y - i * dy) for i in range(length)]
                if all(cell in free_cells for cell in body):
                    self.snake = Snake(body=body, direction=(dx, dy))
                    self.board.set_obstacles(obstacles)
                    return

        # Màn vừa nạp đã chừa các ô của thân cũ. Nếu thiếu chỗ đặt thẳng,
        # giữ thân ở đó và chọn hướng đi được trên bàn hiện tại.
        safe_directions = self._safe_directions()
        if safe_directions and self.snake.direction not in safe_directions:
            self.snake = Snake(body=self.snake.body, direction=safe_directions[0])

    def update_game(self):
        if self.paused or self.state != "playing": return
        now = time.monotonic()
        self._expire_food_if_needed(now)
        if self.started_at is not None: self.elapsed_seconds = int(max(0, now - self.started_at))
        if self.pending_directions: self.snake.change_direction(self.pending_directions.popleft())
        old_level = self.rules.current_level_id
        collision, eaten = move_one_step(self.snake, self.board, self.food)
        self.rules.apply_step_result(collision=collision, eaten_food=eaten, board=self.board,
                                     safe_cells=self.snake.body, now=now)
        self.score = int(self.rules.score)
        if collision is not None or self.rules.is_game_over:
            # Sau khi đã đạt YOU WIN và chọn Chơi tiếp, va chạm kết thúc
            # phần chơi thêm nhưng không được đổi kết quả thắng thành GAME OVER.
            if self._continued_after_victory:
                self._save_score_once()
                self.state = "victory"
                self.paused = True
                self.pause_started = time.monotonic()
            else:
                self._save_score_once()
                self.state = "game_over"
            return
        if self.mode == "practice" and (
            self.rules.is_level_cleared or self.rules.is_victory
        ):
            # Luyện tập luôn ở đúng màn đã chọn, kể cả khi vượt mốc điểm màn 3.
            self.rules._status = self.rules.STATUS_PLAYING
        new_level = self.rules.current_level_id
        if self.mode == "official" and new_level != old_level:
            self._reset_snake_for_next_level()
            self.spawn_new_food()  # màn mới: thức ăn mới, hiệu ứng cũ đã được rules xóa
        elif eaten is not None:
            self.spawn_new_food()
        self._update_step_interval()
        if self.rules.is_victory:
            if self._continued_after_victory:
                self.rules._status = self.rules.STATUS_PLAYING
            else:
                self.state = "victory"
                self.paused = True
                self.pause_started = time.monotonic()

    # ---------- drawing ----------
    def _food_coordinates(self):
        normal = golden = slow = None
        if self.food is None: return normal, golden, slow
        pos = getattr(self.food, "pos", getattr(self.food, "position", None))
        if pos is None: return normal, golden, slow
        pos = tuple(pos)
        kind = getattr(self.food, "food_type", getattr(self.food, "type", "normal"))
        if kind in ("gold", "golden"): golden = pos
        elif kind == "slow": slow = pos
        else: normal = pos
        return normal, golden, slow

    def _draw_board(self, mouse, *, show_controls=True):
        normal, golden, slow = self._food_coordinates()
        ui.draw_game(
            self.screen, self.snake.body, normal, self.score,
            obstacles=self.board.obstacles, level=self.rules.current_level_id,
            elapsed=self.elapsed_seconds, special_food=golden, slow_food=slow,
            paused=self.paused and show_controls, mouse=mouse, show_controls=show_controls,
        )

    def draw(self, mouse):
        if self.state == "menu": self._draw_menu(mouse)
        elif self.state == "level_select": self._draw_level_select(mouse)
        elif self.state == "instructions":
            fn = getattr(ui, "draw_instructions", None)
            if callable(fn): fn(self.screen, mouse)
        elif self.state == "scores":
            try: scores = score_manager.lay_lich_su()
            except (AttributeError, OSError, ValueError): scores = []
            fn = getattr(ui, "draw_scores", None)
            if callable(fn): fn(self.screen, scores, mouse)
        elif self.state == "playing":
            self._draw_board(mouse)
        elif self.state in ("victory", "game_over"):
            if self._can_continue_after_victory():
                self._draw_board(mouse, show_controls=False)
            self._draw_result(mouse)
        elif self.state in ("resume_direction", "stuck_choice"):
            self._draw_board(mouse, show_controls=False)
            self._draw_resume_choice(mouse)
        pygame.display.flip()

    def run(self):
        # Game nhận phím điều khiển, không cần chế độ nhập văn bản của SDL.
        pygame.key.stop_text_input()
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            mouse = pygame.mouse.get_pos()
            for event in pygame.event.get(): self.handle_event(event, mouse)
            if self.state == "playing" and not self.paused:
                self.accumulator += dt
                self._update_step_interval()
                while self.accumulator >= self.step_interval:
                    self.accumulator -= self.step_interval
                    self.update_game()
                    if self.state != "playing" or self.paused: break
            self.draw(mouse)
        pygame.quit()
