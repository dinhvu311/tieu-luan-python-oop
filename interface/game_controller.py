
"""Điều phối trạng thái, sự kiện và vòng lặp Snake Adventure."""

import time
from collections import deque
from types import SimpleNamespace

import pygame

from core.board import Board
from core.objects import Snake, UP, DOWN, LEFT, RIGHT
from core.logic import move_one_step
from mechanics.features import spawn_food
from mechanics.rules import GameRules
from interface import game_ui as ui


BOARD_WIDTH = 20
BOARD_HEIGHT = 16
CELL_SIZE = ui.CELL
STEP_INTERVALS = {
    1: 180,
    2: 145,
    3: 110,
}


class GameController:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Adventure - Neon Edition")

        self.screen = pygame.display.set_mode(
            (ui.WIDTH, ui.HEIGHT)
        )
        self.clock = pygame.time.Clock()

        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)
        self.snake = Snake(
            start_pos=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2),
            length=3
        )
        self.rules = GameRules()

        self.food = None
        self.score = 0
        self.best_score = 0
        self.paused = False

        self.state = "menu"
        self.running = True

        self.accumulator = 0.0
        self.step_interval = 0.180
        self.pending_directions = deque()

        self.pause_started = None

        # Vị trí bàn chơi trên màn hình Pygame.
        self.board_rect = pygame.Rect(
            (ui.WIDTH - BOARD_WIDTH * CELL_SIZE) // 2,
            (ui.HEIGHT - BOARD_HEIGHT * CELL_SIZE) // 2,
            BOARD_WIDTH * CELL_SIZE,
            BOARD_HEIGHT * CELL_SIZE
        )

    def start_game(self):
        """Khởi tạo một ván mới ở màn 1."""
        self.board = Board(BOARD_WIDTH, BOARD_HEIGHT)

        self.snake = Snake(
            start_pos=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2),
            length=3
        )

        self.rules.start_game(
            level_id=1,
            board=self.board,
            safe_cells=self.snake.body
        )

        # Theo cấu hình Excel: màn 1 không có vật cản.
        self.board.set_obstacles(set())

        self.score = 0
        self.paused = False
        self.accumulator = 0.0
        self.pending_directions.clear()

        self.step_interval = STEP_INTERVALS[1] / 1000
        self.spawn_new_food()

        self.state = "playing"

    def spawn_new_food(self):
        """Sinh thức ăn tại ô trống trên bàn."""
        self.food = spawn_food(
            self.board,
            occupied_positions=self.snake.body,
            weights=(75, 15, 10),
            spawn_time=time.time()
        )

    def queue_direction(self, direction):
        """Xếp hướng di chuyển, không cho quay ngược thân rắn."""
        current = (
            self.pending_directions[-1]
            if self.pending_directions
            else self.snake.direction
        )

        opposite = {
            UP: DOWN,
            DOWN: UP,
            LEFT: RIGHT,
            RIGHT: LEFT
        }

        if direction == current:
            return

        if direction == opposite.get(current):
            return

        self.pending_directions.append(direction)

    def set_pause(self, value):
        """Tạm dừng hoặc tiếp tục, giữ nguyên thời gian tồn tại của mồi."""
        if value == self.paused:
            return

        if value:
            self.paused = True
            self.pause_started = time.time()
        else:
            paused_duration = (
                time.time() - self.pause_started
                if self.pause_started is not None
                else 0
            )

            # Bù thời gian tạm dừng vào thời điểm sinh mồi.
            if self.food is not None:
                for attr in ("spawn_time", "_spawn_time"):
                    if hasattr(self.food, attr):
                        old_value = getattr(self.food, attr)
                        if isinstance(old_value, (int, float)):
                            setattr(
                                self.food,
                                attr,
                                old_value + paused_duration
                            )
                        break

            self.pause_started = None
            self.paused = False

    def handle_event(self, event, mouse):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.menu_action(mouse)

                if action == "play":
                    self.start_game()
                elif action == "help":
                    self.state = "instructions"
                elif action == "quit":
                    self.running = False

        elif self.state == "instructions":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ui.instructions_action(mouse) == "home":
                    self.state = "menu"

        elif self.state == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.set_pause(not self.paused)
                    return

                if not self.paused:
                    keys = {
                        pygame.K_UP: UP,
                        pygame.K_w: UP,
                        pygame.K_DOWN: DOWN,
                        pygame.K_s: DOWN,
                        pygame.K_LEFT: LEFT,
                        pygame.K_a: LEFT,
                        pygame.K_RIGHT: RIGHT,
                        pygame.K_d: RIGHT
                    }

                    if event.key in keys:
                        self.queue_direction(keys[event.key])

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                action = ui.game_action(mouse, self.paused)

                if action == "pause":
                    self.set_pause(not self.paused)
                elif action == "home":
                    self.set_pause(False)
                    self.state = "menu"

        elif self.state in ("game_over", "victory"):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.game_over_action(mouse)

                if action == "again":
                    self.start_game()
                elif action == "home":
                    self.state = "menu"

    def update_game(self):
        """Thực hiện một bước di chuyển và cập nhật luật chơi."""
        if self.paused:
            return

        if self.pending_directions:
            direction = self.pending_directions.popleft()
            self.snake.change_direction(direction)

        collision, eaten_food = move_one_step(
            self.snake,
            self.board,
            self.food
        )

        self.rules.apply_step_result(
            collision=collision,
            eaten_food=eaten_food,
            board=self.board,
            safe_cells=self.snake.body,
            now=time.time()
        )

        self.score = self.rules.score

        if collision is not None or self.rules.is_game_over:
            self.state = "game_over"
            self.best_score = max(self.best_score, self.score)
            return

        if eaten_food is not None:
            self.best_score = max(self.best_score, self.score)
            self.spawn_new_food()

        if self.rules.is_level_cleared:
            if self.rules.proceed_next_level(
                board=self.board,
                safe_cells=self.snake.body
            ):
                level_id = self.rules.current_level_id
                self.step_interval = (
                    STEP_INTERVALS.get(level_id, 110) / 1000
                )
                self.pending_directions.clear()
                self.accumulator = 0.0
                self.spawn_new_food()
            elif self.rules.is_victory:
                self.state = "victory"
                self.best_score = max(self.best_score, self.score)

        if self.rules.is_victory:
            self.state = "victory"

    def make_ui_game(self):
        """Chuyển dữ liệu logic thành cấu trúc mà game_ui.py đang sử dụng."""
        food_view = None

        if self.food is not None:
            position = getattr(
                self.food,
                "position",
                getattr(self.food, "pos", None)
            )

            food_type = getattr(
                self.food,
                "food_type",
                getattr(self.food, "kind", "normal")
            )

            if food_type == "golden":
                food_type = "gold"

            food_view = SimpleNamespace(
                pos=position,
                type=food_type
            )

        return SimpleNamespace(
            score=self.score,
            best_score=self.best_score,
            board=self.board_rect,
            food=food_view,
            snake=self.snake.body,
            paused=self.paused
        )

    def draw(self, mouse):
        if self.state == "menu":
            ui.draw_menu(self.screen, mouse)

        elif self.state == "instructions":
            ui.draw_instructions(self.screen, mouse)

        elif self.state == "playing":
            ui.draw_game(
                self.screen,
                self.make_ui_game(),
                mouse
            )

        elif self.state in ("game_over", "victory"):
            ui.draw_game_over(
                self.screen,
                mouse,
                self.score,
                self.best_score
            )

            if self.state == "victory":
                # Hiển thị thông báo thắng trên màn kết quả.
                font = pygame.font.SysFont("arial", 30, bold=True)
                message = font.render(
                    "CHUC MUNG BAN DA CHIEN THANG!",
                    True,
                    ui.GREEN
                )
                rect = message.get_rect(
                    center=(ui.WIDTH // 2, 375)
                )
                self.screen.blit(message, rect)

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            mouse = pygame.mouse.get_pos()

            for event in pygame.event.get():
                self.handle_event(event, mouse)

            if self.state == "playing" and not self.paused:
                self.accumulator += dt

                while self.accumulator >= self.step_interval:
                    self.accumulator -= self.step_interval
                    self.update_game()

                    if self.state != "playing":
                        break

            self.draw(mouse)

        pygame.quit()


