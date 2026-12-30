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
GRID = (17, 65, 45)

MENU_BUTTONS = {}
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
    _text(screen, label, 21, WHITE, rect.center, True)


def draw_background(screen):
    screen.fill(BG)
    for x, y in ((25,25),(55,25),(85,25),(25,55),(55,55),
                 (905,25),(935,25),(965,55),(25,575),(55,605),(925,585)):
        pygame.draw.rect(screen, (8, 65, 38), (x, y, 20, 20), border_radius=3)


def draw_menu(screen, mouse):
    draw_background(screen)
    _text(screen, "SNAKE GAME", 64, GREEN, (WIDTH//2, 145), True)
    _text(screen, "NEON EDITION", 19, MUTED, (WIDTH//2, 194), True)
    _text(screen, "A GAME OF SKILL & REFLEX", 15, MUTED, (WIDTH//2, 230))
    MENU_BUTTONS.clear()
    for i, (key, label) in enumerate((("play","CHOI GAME"),
                                      ("help","HUONG DAN"),
                                      ("quit","THOAT"))):
        rect = pygame.Rect(WIDTH//2-150, 285+i*75, 300, 56)
        _button(screen, rect, label, mouse, i == 0)
        MENU_BUTTONS[key] = rect


def menu_action(mouse):
    return next((key for key, rect in MENU_BUTTONS.items()
                 if rect.collidepoint(mouse)), None)


def draw_instructions(screen, mouse):
    global INSTRUCTION_BACK_BUTTON
    draw_background(screen)
    panel = pygame.Rect(95, 65, WIDTH-190, HEIGHT-130)
    pygame.draw.rect(screen, PANEL, panel, border_radius=22)
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=22)
    _text(screen, "HUONG DAN", 42, GREEN, (WIDTH//2, 125), True)
    lines = ("DI CHUYEN: Phim mui ten hoac W, A, S, D.",
             "MUC TIEU: An thuc an de tang chieu dai va diem so.",
             "LUU Y: Tranh va vao tuong va than ran.",
             "TAM DUNG: Nhan P hoac ESC trong luc choi.")
    for i, line in enumerate(lines):
        _text(screen, line, 22, WHITE, (WIDTH//2, 225+i*58))
    INSTRUCTION_BACK_BUTTON = pygame.Rect(WIDTH//2-110, HEIGHT-115, 220, 48)
    _button(screen, INSTRUCTION_BACK_BUTTON, "QUAY LAI", mouse, True)


def instructions_action(mouse):
    return "home" if INSTRUCTION_BACK_BUTTON.collidepoint(mouse) else None


def draw_game(screen, game, mouse):
    draw_background(screen)
    _text(screen, f"DIEM: {game.score}", 26, GREEN, (95, 90), True)
    _text(screen, f"KY LUC: {game.best_score}", 18, YELLOW, (95, 130), True)
    board = game.board
    pygame.draw.rect(screen, PANEL, board, border_radius=12)
    pygame.draw.rect(screen, GREEN_DARK, board, 2, border_radius=12)
    for x in range(board.left, board.right, CELL):
        pygame.draw.line(screen, GRID, (x,board.top), (x,board.bottom))
    for y in range(board.top, board.bottom, CELL):
        pygame.draw.line(screen, GRID, (board.left,y), (board.right,y))
    food = game.food
    if food is not None:
        fx = board.left + food.pos[0]*CELL + CELL//2
        fy = board.top + food.pos[1]*CELL + CELL//2
        color = YELLOW if food.type == "gold" else RED
        pygame.draw.circle(screen, color, (fx,fy), CELL//2-2)
    for i, (sx, sy) in enumerate(game.snake):
        rect = pygame.Rect(board.left+sx*CELL+1, board.top+sy*CELL+1,
                           CELL-2, CELL-2)
        pygame.draw.rect(screen, GREEN if i == 0 else (25,190,75),
                         rect, border_radius=5)
    _button(screen, pygame.Rect(845,120,125,55),
            "TIEP TUC" if game.paused else "TAM DUNG", mouse)
    _button(screen, pygame.Rect(845,195,125,55), "TRANG CHU", mouse)
    if game.paused:
        shade = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        shade.fill((0,0,0,175))
        screen.blit(shade, (0,0))
        _text(screen, "DA TAM DUNG", 46, GREEN,
              (WIDTH//2, HEIGHT//2-55), True)
        _button(screen, pygame.Rect(WIDTH//2-110,HEIGHT//2+15,220,50),
                "TIEP TUC", mouse, True)
        _button(screen, pygame.Rect(WIDTH//2-110,HEIGHT//2+75,220,50),
                "TRANG CHU", mouse)


def game_action(mouse, paused=False):
    if paused:
        if pygame.Rect(WIDTH//2-110,HEIGHT//2+15,220,50).collidepoint(mouse):
            return "pause"
        if pygame.Rect(WIDTH//2-110,HEIGHT//2+75,220,50).collidepoint(mouse):
            return "home"
    if pygame.Rect(845,120,125,55).collidepoint(mouse):
        return "pause"
    if pygame.Rect(845,195,125,55).collidepoint(mouse):
        return "home"
    return None


def draw_game_over(screen, mouse, score, best):
    draw_background(screen)
    _text(screen, "GAME OVER", 64, RED, (WIDTH//2,155), True)
    panel = pygame.Rect(WIDTH//2-220,215,440,135)
    pygame.draw.rect(screen, PANEL, panel, border_radius=18)
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=18)
    _text(screen, f"DIEM CUA BAN: {score}", 27, WHITE, (WIDTH//2,260), True)
    _text(screen, f"KY LUC: {best}", 24, YELLOW, (WIDTH//2,310), True)
    again = pygame.Rect(WIDTH//2-220,405,200,58)
    home = pygame.Rect(WIDTH//2+20,405,200,58)
    _button(screen, again, "CHOI LAI", mouse, True)
    _button(screen, home, "TRANG CHU", mouse)
    GAME_OVER_BUTTONS.clear()
    GAME_OVER_BUTTONS.update(again=again, home=home)


def game_over_action(mouse):
    return next((key for key, rect in GAME_OVER_BUTTONS.items()
                 if rect.collidepoint(mouse)), None)
