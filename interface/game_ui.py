import pygame

WIDTH, HEIGHT = 1000, 650
CELL = 20
BG = (4, 18, 14)
PANEL = (7, 35, 25)
GREEN = (55, 255, 105)
GREEN_DARK = (16, 115, 61)
WHITE = (240, 255, 245)
MUTED = (150, 190, 165)
RED = (255, 65, 75)
YELLOW = (255, 215, 0)
BLUE = (80, 180, 255)
GRID = (17, 65, 45)
OBSTACLE = (115, 125, 135)

MENU_BUTTONS = {}
LEVEL_BUTTONS = {}
INSTRUCTION_BACK_BUTTON = pygame.Rect(0, 0, 0, 0)
GAME_OVER_BUTTONS = {}


def _font(size, bold=False):
    return pygame.font.SysFont("arial", size, bold=bold)


def _text(screen, value, size, color, center, bold=False):
    image = _font(size, bold).render(str(value), True, color)
    rect = image.get_rect(center=center)
    screen.blit(image, rect)


def _button(screen, rect, label, mouse, primary=False):
    hover = rect.collidepoint(mouse)
    fill = (10, 155, 65) if hover and primary else (
        (12, 65, 43) if hover else ((5, 125, 49) if primary else PANEL))
    border = GREEN if primary or hover else GREEN_DARK
    pygame.draw.rect(screen, border, rect, border_radius=13)
    pygame.draw.rect(screen, fill, rect.inflate(-4, -4), border_radius=11)
