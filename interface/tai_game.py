"""Logic trò chơi Snake Adventure; tách khỏi phần giao diện."""
import random
import time
import pygame

CELL = 20
TICK = 0.12


class Food:
    """Thức ăn có vị trí, loại và thời điểm xuất hiện."""
    def __init__(self, pos, kind="normal", spawn_time=None):
        self.pos = tuple(pos)
        self.kind = kind
        self.spawn_time = time.monotonic() if spawn_time is None else spawn_time

    @property
    def type(self):
        """Tương thích với cách gọi type trong bản giao diện cũ."""
        return self.kind


class Game:
    GOLD_FOOD_LIFETIME = 5.0
    NORMAL_SCORE = 10
    GOLD_SCORE = 50

    def __init__(self):
        self.board = pygame.Rect(180, 65, 640, 500)
        self.best_score = 0
        self.reset()

    def reset(self):
        self.snake = [(15, 12), (14, 12), (13, 12)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.timer = 0.0
        self.paused = False
        self.dead = False
        self.food = self.new_food()

    def new_food(self, food_type=None):
        cols = self.board.width // CELL
        rows = self.board.height // CELL
        occupied = set(self.snake)
        free = [(x, y) for x in range(cols) for y in range(rows)
                if (x, y) not in occupied]
        if not free:
            self.dead = True
            return None
        return Food(random.choice(free), food_type or "normal")

    def apply_effect(self, food):
        """Món thường grow=True; món vàng và món chậm grow=False."""
        if food is None:
            return False
        return food.type == "normal"

    def set_direction(self, direction):
        if direction not in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            return
        if direction != (-self.direction[0], -self.direction[1]):
            self.next_direction = direction

    def move_one_step(self, active_food):
        """Di chuyển một ô; chỉ nhận thức ăn đang còn hiệu lực."""
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        nx, ny = hx + self.direction[0], hy + self.direction[1]
        cols, rows = self.board.width // CELL, self.board.height // CELL

        if nx < 0 or ny < 0 or nx >= cols or ny >= rows:
            self.dead = True
            return

        new_head = (nx, ny)
        eating = active_food is not None and new_head == active_food.pos
        grow = self.apply_effect(active_food) if eating else False
        collision_body = self.snake if grow else self.snake[:-1]
        if new_head in collision_body:
            self.dead = True
            return

        self.snake.insert(0, new_head)
        if eating:
            if active_food.type == "gold":
                self.score += self.GOLD_SCORE
            elif active_food.type == "normal":
                self.score += self.NORMAL_SCORE
            # Món slow không tự cộng điểm khi chưa có quy tắc chung của nhóm.
            self.best_score = max(self.best_score, self.score)
            self.food = self.new_food()
        elif not grow:
            self.snake.pop()

    def update(self, dt):
        """Hết hạn món vàng trước khi lấy active_food và gọi move_one_step."""
        if self.paused or self.dead:
            return
        self.timer += dt
        if self.timer < TICK:
            return
        self.timer -= TICK

        if (self.food is not None and self.food.type == "gold"
                and time.monotonic() - self.food.spawn_time
                >= self.GOLD_FOOD_LIFETIME):
            self.food = self.new_food()

        active_food = self.food
        self.move_one_step(active_food)
