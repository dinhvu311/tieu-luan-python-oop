"""Điều phối màn hình, sự kiện và luật chơi Snake Adventure."""

from collections import deque
import json
import time
from pathlib import Path

import pygame

from core.board import Board
from core.objects import Snake, UP, DOWN, LEFT, RIGHT
from core.logic import move_one_step
from mechanics.features import spawn_food
from mechanics.rules import GameRules
from interface import game_ui as ui
from interface import score_manager


# Cấu hình bàn chơi theo thống nhất của nhóm.
BOARD_WIDTH = 20
BOARD_HEIGHT = 16
STEP_INTERVALS = {1: 0.180, 2: 0.145, 3: 0.110}

KEY_DIRECTIONS = {
    pygame.K_UP: UP, pygame.K_w: UP,
    pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
}


class GameController:
    """Kết nối core, mechanics, luật chơi và giao diện."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Adventure")
        self.screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
        self.clock = pygame.time.Clock()

        self.board_rect = pygame.Rect(
            180, 65, BOARD_WIDTH * ui.CELL, BOARD_HEIGHT * ui.CELL
        )
        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)
        self.rules = GameRules()

        self.snake = None
        self.food = None
        self.score = 0
        self.best_score = 0
        self.paused = False
        self.state = "menu"
        self.selected_level = 1
        self.running = True

        # Chỉ giữ một hướng rẽ cho nhịp kế tiếp.
        self.pending_directions = deque(maxlen=1)
        self.step_interval = STEP_INTERVALS[1]
        self.accumulator = 0.0
        self.pause_started = None
        self._score_saved = False

        self.started_at = None
        self.elapsed_seconds = 0
        self._load_best_score()

        # Không tự start_game ở đây: người chơi phải bấm Play tại menu.

    # ---------- Lưu điểm ----------
    def _load_best_score(self):
        """Đọc kỷ lục từ score_manager."""
        try:
            self.best_score = int(score_manager.lay_ky_luc())
        except (AttributeError, TypeError, ValueError, OSError):
            self.best_score = 0

    def _save_score_once(self):
        """Lưu kết quả một lần khi ván chơi kết thúc."""
        if self._score_saved:
            return
        self._score_saved = True
        try:
            self.best_score = int(
                score_manager.cap_nhat_diem("Player", int(self.score))
            )
        except (AttributeError, TypeError, ValueError, OSError):
            self.best_score = max(self.best_score, int(self.score))

    # ---------- Khởi tạo / thức ăn ----------
    def start_game(self, level_id=1):
        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)
        start_x, start_y = BOARD_WIDTH // 2, BOARD_HEIGHT // 2
        self.snake = Snake(start_pos=(start_x, start_y), length=3)

        self.rules.start_game(
            level_id=level_id,
            board=self.board,
            safe_cells=self.snake.body,
        )

        self.score = 0
        self.paused = False
        self.pause_started = None
        self.pending_directions.clear()
        self.accumulator = 0.0
        self._score_saved = False
        self.selected_level = level_id
        self.started_at = time.monotonic()
        self.elapsed_seconds = 0
        self.state = "playing"
        self._update_step_interval()
        self.spawn_new_food()

    def spawn_new_food(self):
        self.food = spawn_food(
            self.board,
            occupied_positions=self.snake.body,
            weights=(75, 15, 10),
            spawn_time=time.monotonic(),
        )

    def _expire_food_if_needed(self, now):
        """Đổi món ăn đã hết hạn trước khi kiểm tra rắn có ăn hay không."""
        if self.food is None:
            self.spawn_new_food()
            return

        is_expired = getattr(self.food, "is_expired", None)
        if callable(is_expired) and is_expired(now=now):
            self.spawn_new_food()

    # ---------- Điều khiển ----------
    @staticmethod
    def _opposite(direction):
        return (-direction[0], -direction[1])

    def queue_direction(self, direction):
        """Chống quay ngược và tránh chuỗi phím nhanh làm mất hướng hợp lệ."""
        current = self.snake.direction
        if direction == current or direction == self._opposite(current):
            return

        if self.pending_directions:
            pending = self.pending_directions[-1]
            if direction == pending or direction == self._opposite(pending):
                return

        self.pending_directions.clear()
        self.pending_directions.append(direction)

    def set_pause(self, should_pause=None):
        new_value = (not self.paused) if should_pause is None else bool(should_pause)
        if new_value == self.paused:
            return

        now = time.monotonic()
        if new_value:
            self.paused = True
            self.pause_started = now
            self.accumulator = 0.0
            self.rules.pause()
            return

        paused_for = 0.0
        if self.pause_started is not None:
            paused_for = max(0.0, now - self.pause_started)

        # BaseFood dùng monotonic; dời mốc spawn để thời gian pause
        # không bị tính vào thời hạn tồn tại của thức ăn.
        if self.food is not None and hasattr(self.food, "_spawn_time"):
            self.food._spawn_time += paused_for
        if self.rules._slow_until is not None:
            self.rules._slow_until += paused_for

        self.pause_started = None
        self.paused = False
        if self.started_at is not None:
            self.started_at += paused_for  # Không tính thời gian tạm dừng.
        self.accumulator = 0.0
        self.rules.resume()
        self._update_step_interval()

    def handle_event(self, event, mouse):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.menu_action(mouse)
                if action == "play":
                    self.state = "level_select"
                elif action == "help":
                    self.state = "instructions"
                elif action == "scores":
                    self.state = "scores"
                elif action == "quit":
                    self.running = False
            return

        if self.state == "level_select":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                level_id = ui.level_select_action(mouse)
                if level_id in (1, 2, 3):
                    self.selected_level = level_id
                    self.start_game(level_id=level_id)
                elif level_id == "home":
                    self.state = "menu"
            return

        if self.state == "scores":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ui.scores_action(mouse) == "home":
                    self.state = "menu"
            return

        if self.state == "instructions":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ui.instructions_action(mouse) == "home":
                    self.state = "menu"
            return

        if self.state in ("game_over", "victory"):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.game_over_action(mouse)
                if action == "replay":
                    self.start_game(level_id=self.selected_level)
                elif action == "home":
                    self.state = "menu"
            return

        if self.state == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.set_pause()
                elif not self.paused and event.key in KEY_DIRECTIONS:
                    self.queue_direction(KEY_DIRECTIONS[event.key])

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.paused:
                    action = ui.pause_action(mouse)
                    if action == "resume":
                        self.set_pause(False)
                    elif action == "home":
                        self.set_pause(False)
                        self.state = "menu"
                else:
                    action = ui.game_action(mouse, self.paused)
                    if action == "pause":
                        self.set_pause(True)
                    elif action == "home":
                        self.state = "menu"

    # ---------- Nhịp chơi ----------
    def _update_step_interval(self):
        """Tính tốc độ từ GameRules, không đọc thuộc tính private."""
        now = time.monotonic()
        level_id = int(getattr(self.rules, "current_level_id", 1) or 1)
        base_interval = STEP_INTERVALS.get(level_id, STEP_INTERVALS[1])

        try:
            current_speed = float(self.rules.get_current_speed(now=now))
            base_speed = float(self.rules.current_level.base_speed)
        except (AttributeError, TypeError, ValueError):
            self.step_interval = base_interval
            return

        if current_speed <= 0 or base_speed <= 0:
            self.step_interval = base_interval
            return

        # SlowFood multiplier = 1/1.5 làm bước đi chậm hơn 1,5 lần.
        speed_multiplier = current_speed / base_speed
        self.step_interval = base_interval / speed_multiplier

    def update_game(self):
        if self.paused or self.state != "playing":
            return

        now = time.monotonic()
        self._expire_food_if_needed(now)
        if self.started_at is not None:
            self.elapsed_seconds = int(max(0, now - self.started_at))

        if self.pending_directions:
            direction = self.pending_directions.popleft()
            self.snake.change_direction(direction)

        old_level = int(getattr(self.rules, "current_level_id", 1) or 1)
        collision, eaten_food = move_one_step(
            self.snake, self.board, self.food
        )

        self.rules.apply_step_result(
            collision=collision,
            eaten_food=eaten_food,
            board=self.board,
            safe_cells=self.snake.body,
            now=now,
        )

        self.score = int(self.rules.score)
        self.best_score = max(self.best_score, self.score)

        if collision is not None or self.rules.is_game_over:
            self._save_score_once()
            self.state = "game_over"
            return

        new_level = int(
            getattr(self.rules, "current_level_id", old_level) or old_level
        )
        if eaten_food is not None or new_level != old_level:
            # Chỉ tạo một món mới, kể cả khi vừa ăn và vừa lên cấp.
            self.spawn_new_food()

        self._update_step_interval()

        if self.rules.is_victory:
            self._save_score_once()
            self.state = "victory"

    # ---------- Adapter / vẽ UI ----------
    def _food_coordinates(self):
        """Tách tọa độ thức ăn thường, vàng và làm chậm cho UI."""
        normal_food = None
        golden_food = None
        slow_food = None
        if self.food is None:
            return normal_food, golden_food, slow_food

        position = getattr(self.food, "pos", None)
        if position is None:
            position = getattr(self.food, "position", None)
        if position is None:
            return normal_food, golden_food, slow_food

        position = tuple(position)
        food_type = getattr(
            self.food, "food_type",
            getattr(self.food, "type", "normal")
        )
        if food_type in ("gold", "golden"):
            golden_food = position
        elif food_type == "slow":
            slow_food = position
        else:
            normal_food = position
        return normal_food, golden_food, slow_food

    def draw(self, mouse):
        if self.state == "menu":
            ui.draw_menu(self.screen, mouse)
        elif self.state == "level_select":
            ui.draw_level_select(self.screen, mouse)
        elif self.state == "instructions":
            ui.draw_instructions(self.screen, mouse)
        elif self.state == "scores":
            scores = [item["diem"] for item in score_manager.lay_lich_su()]
            ui.draw_scores(self.screen, scores, mouse)
        elif self.state == "playing":
            food_position, golden_food, slow_food = self._food_coordinates()
            ui.draw_game(
                self.screen,
                self.snake.body,
                food_position,
                self.score,
                obstacles=self.board.obstacles,
                level=getattr(self.rules, "current_level_id", self.selected_level),
                elapsed=self.elapsed_seconds,
                special_food=golden_food,
                slow_food=slow_food,
                paused=self.paused,
                mouse=mouse,
            )
        elif self.state in ("game_over", "victory"):
            ui.draw_game_over(
                self.screen,
                self.score,
                mouse,
                high_score=self.best_score,
                victory=(self.state == "victory"),
            )

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            mouse = pygame.mouse.get_pos()

            for event in pygame.event.get():
                self.handle_event(event, mouse)

            if self.state == "playing" and not self.paused:
                self.accumulator += dt
                self._update_step_interval()

                while self.accumulator >= self.step_interval:
                    self.accumulator -= self.step_interval
                    self.update_game()
                    if self.state != "playing" or self.paused:
                        break

            self.draw(mouse)

        pygame.quit()
