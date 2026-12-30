"""Điểm chạy chính cho phần đóng góp của Tài."""
import pygame
from interface.game_controller import Game
from interface import game_ui as ui


def main():
    pygame.init()
    pygame.display.set_caption("Snake Adventure - Neon Edition")
    screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
    clock = pygame.time.Clock()
    game = Game()
    state = "menu"
    best_score = 0
    running = True

    while running:
        dt = clock.tick(60) / 1000
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif state == "menu" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.menu_action(mouse)
                if action == "play":
                    game.reset()
                    state = "playing"
                elif action == "help":
                    state = "instructions"
                elif action == "quit":
                    running = False
            elif state == "instructions" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ui.instructions_action(mouse) == "home":
                    state = "menu"
            elif state == "playing":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_p):
                        game.paused = not game.paused
                    elif not game.paused:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            game.set_direction((0,-1))
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            game.set_direction((0,1))
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            game.set_direction((-1,0))
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            game.set_direction((1,0))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    action = ui.game_action(mouse, game.paused)
                    if action == "home":
                        state = "menu"
                    elif action == "pause":
                        game.paused = not game.paused
            elif state == "game_over" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = ui.game_over_action(mouse)
                if action == "again":
                    game.reset()
                    state = "playing"
                elif action == "home":
                    state = "menu"

        if state == "menu":
            ui.draw_menu(screen, mouse)
        elif state == "instructions":
            ui.draw_instructions(screen, mouse)
        elif state == "playing":
            game.update(dt)
            ui.draw_game(screen, game, mouse)
            if game.dead:
                best_score = max(best_score, game.score, game.best_score)
                state = "game_over"
        elif state == "game_over":
            ui.draw_game_over(screen, mouse, game.score, best_score)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
