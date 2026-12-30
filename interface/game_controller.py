"""Điều phối trạng thái, sự kiện và vòng lặp của trò chơi."""
import pygame
from mechanics.game import Game
from interface import game_ui as ui


class GameController:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Adventure - Neon Edition")
        self.screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
        self.clock = pygame.time.Clock()
        self.game = Game()
        self.state = "menu"
        self.running = True

    def handle_event(self, event, mouse):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.state == "menu" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            action = ui.menu_action(mouse)
            if action == "play":
                self.game.reset()
                self.state = "playing"
            elif action == "help":
                self.state = "instructions"
            elif action == "quit":
                self.running = False

        elif self.state == "instructions" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if ui.instructions_action(mouse) == "home":
                self.state = "menu"

        elif self.state == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.game.paused = not self.game.paused
                elif not self.game.paused:
                    keys = {
                        pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                        pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
                        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
                        pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
                    }
                    if event.key in keys:
                        self.game.set_direction(keys[event.key])
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.game_action(mouse, self.game.paused)
                if action == "home":
                    self.state = "menu"
                elif action == "pause":
                    self.game.paused = not self.game.paused

        elif self.state == "game_over" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            action = ui.game_over_action(mouse)
            if action == "again":
                self.game.reset()
                self.state = "playing"
            elif action == "home":
                self.state = "menu"

    def draw(self, mouse):
        if self.state == "menu":
            ui.draw_menu(self.screen, mouse)
        elif self.state == "instructions":
            ui.draw_instructions(self.screen, mouse)
        elif self.state == "playing":
            ui.draw_game(self.screen, self.game, mouse)
        elif self.state == "game_over":
            ui.draw_game_over(self.screen, mouse, self.game.score, self.game.best_score)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            mouse = pygame.mouse.get_pos()
            for event in pygame.event.get():
                self.handle_event(event, mouse)

            if self.state == "playing":
                self.game.update(dt)
                if self.game.dead:
                    self.state = "game_over"

            self.draw(mouse)

        pygame.quit()

