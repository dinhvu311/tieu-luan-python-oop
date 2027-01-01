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
