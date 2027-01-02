import pygame

WIDTH, HEIGHT = 1000, 650
CELL = 26
BOARD_RECT = pygame.Rect(240, 105, 20 * CELL, 16 * CELL)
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
    """Vẽ nút với cỡ chữ tự co để không chạm viền ở màn hình khác nhau."""
    hover = rect.collidepoint(mouse)
    fill = (10, 155, 65) if hover and primary else (
        (12, 65, 43) if hover else ((5, 125, 49) if primary else PANEL))
    border = GREEN if primary or hover else GREEN_DARK
    pygame.draw.rect(screen, border, rect, border_radius=13)
    inner = rect.inflate(-4, -4)
    pygame.draw.rect(screen, fill, inner, border_radius=11)

    max_width = max(1, inner.width - 20)
    font_size = 21
    font = _font(font_size, True)
    while font_size > 12 and font.size(str(label))[0] > max_width:
        font_size -= 1
        font = _font(font_size, True)
    image = font.render(str(label), True, WHITE)
    screen.blit(image, image.get_rect(center=rect.center))


def draw_background(screen):
    screen.fill(BG)
    # Trang trí chỉ nằm sát mép cửa sổ, không đè lên vùng thông tin bên trái.
    for x, y in ((25, 25), (55, 25), (85, 25),
                 (905, 25), (935, 25), (965, 55),
                 (25, 585), (55, 605), (925, 585)):
        pygame.draw.rect(screen, (8, 65, 38), (x, y, 16, 16), border_radius=3)


def draw_menu(screen, mouse):
    draw_background(screen)
    _text(screen, "SNAKE GAME", 64, GREEN, (WIDTH//2, 145), True)
    _text(screen, "NEON EDITION", 19, MUTED, (WIDTH//2, 194), True)
    _text(screen, "A GAME OF SKILL & REFLEX", 15, MUTED, (WIDTH//2, 230))
    MENU_BUTTONS.clear()
    for i, (key, label) in enumerate((("play","CHOI GAME"),
                                      ("help","HUONG DAN"),
                                      ("scores","BANG DIEM"),
                                      ("quit","THOAT"))):
        rect = pygame.Rect(WIDTH//2-150, 270+i*70, 300, 54)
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
    lines = (
        "DI CHUYEN: Dung phim mui ten hoac W, A, S, D.",
        "MOI DO: +10 diem va ran dai them 1 o.",
        "MOI VANG: +50 diem, bien mat sau 5 giay neu khong an.",
        "MOI XANH DUONG: Lam cham ran trong 5 giay.",
        "3 MAN: Moc diem lan luot 50 / 120 / 200.",
        "CHINH THUC: Tu dong qua man khi dat moc diem.",
        "LUYEN TAP: O lai man da chon, khong tu dong qua man.",
        "YOU WIN: Co the choi tiep hoac ket thuc va luu diem.",
        "LUU Y: Tranh tuong, vat can va than ran. Nhan P/ESC de tam dung.",
    )
    for i, line in enumerate(lines):
        _text(screen, line, 17, WHITE, (WIDTH//2, 190+i*38))
    INSTRUCTION_BACK_BUTTON = pygame.Rect(WIDTH//2-110, HEIGHT-115, 220, 48)
    _button(screen, INSTRUCTION_BACK_BUTTON, "QUAY LAI", mouse, True)


def instructions_action(mouse):
    return "home" if INSTRUCTION_BACK_BUTTON.collidepoint(mouse) else None


def draw_game(screen, snake, food, score, obstacles=(), level=1,
              elapsed=0, special_food=None, paused=False, mouse=(0, 0),
              slow_food=None, *, show_controls=True, mode="official",
              high_score=None, golden_remaining=None, slow_remaining=None,
              preparing_level=False):
    """Vẽ bàn chơi 20x16; thời gian hiệu ứng có thể được truyền từ controller."""
    draw_background(screen)

    try:
        if high_score is None:
            from interface import score_manager
            high_score = score_manager.lay_ky_luc()
        high_score = int(high_score)
    except (ImportError, AttributeError, TypeError, ValueError, OSError):
        high_score = 0

    elapsed = max(0, int(elapsed))
    _text(screen, f"DIEM: {score}", 25, GREEN, (112, 65), True)
    _text(screen, f"KY LUC: {max(high_score, int(score))}", 17, YELLOW, (112, 98), True)
    _text(screen, f"MAN: {level}  |  MOC: { {1: 50, 2: 120, 3: 200}.get(int(level), 200) }",
          16, WHITE, (112, 132), True)
    _text(screen, "CHINH THUC" if mode == "official" else "LUYEN TAP - GIU NGUYEN MAN",
          13, MUTED, (112, 162), True)
    _text(screen, f"THOI GIAN: {elapsed//60:02d}:{elapsed%60:02d}",
          15, WHITE, (112, 190), True)

    board = BOARD_RECT
    pygame.draw.rect(screen, PANEL, board, border_radius=12)
    pygame.draw.rect(screen, GREEN_DARK, board, 2, border_radius=12)
    # Chỉ vẽ đường lưới bên trong, không kéo đường qua phần bo góc.
    for col in range(1, 20):
        x = board.left + col * CELL
        pygame.draw.line(screen, GRID, (x, board.top + 2), (x, board.bottom - 2))
    for row in range(1, 16):
        y = board.top + row * CELL
        pygame.draw.line(screen, GRID, (board.left + 2, y), (board.right - 2, y))

    for ox, oy in obstacles or ():
        rect = pygame.Rect(board.left + ox*CELL + 1,
                           board.top + oy*CELL + 1, CELL-2, CELL-2)
        pygame.draw.rect(screen, OBSTACLE, rect, border_radius=3)
        pygame.draw.rect(screen, (55, 65, 75), rect, 1, border_radius=3)

    for position, color in ((food, RED), (special_food, YELLOW), (slow_food, BLUE)):
        if position is None:
            continue
        x, y = position
        center = (board.left + x * CELL + CELL // 2,
                  board.top + y * CELL + CELL // 2)
        pygame.draw.circle(screen, color, center, CELL // 2 - 3)

    for i, (sx, sy) in enumerate(snake):
        rect = pygame.Rect(board.left+sx*CELL+1, board.top+sy*CELL+1,
                           CELL-2, CELL-2)
        pygame.draw.rect(screen, GREEN if i == 0 else (25,190,75),
                         rect, border_radius=5)

    # Cột phải dành cho nút và đồng hồ hiệu ứng.
    if golden_remaining is not None:
        _text(screen, f"MOI VANG: {max(0, float(golden_remaining)):.1f}s",
              14, YELLOW, (875, 80), True)
    if slow_remaining is not None:
        _text(screen, f"LAM CHAM: {max(0, float(slow_remaining)):.1f}s",
              14, BLUE, (875, 102), True)
    if preparing_level:
        _text(screen, "CHUAN BI MAN MOI...", 18, YELLOW,
              (board.centerx, board.bottom + 30), True)

    if not show_controls:
        return

    side_pause = pygame.Rect(820, 145, 155, 52)
    side_home = pygame.Rect(820, 212, 155, 52)
    if paused:
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 175))
        screen.blit(shade, (0, 0))
        _text(screen, "DA TAM DUNG", 46, GREEN,
              (WIDTH//2, HEIGHT//2-75), True)
        _button(screen, pygame.Rect(WIDTH//2-125, HEIGHT//2-5, 250, 52),
                "TIEP TUC", mouse, True)
        _button(screen, pygame.Rect(WIDTH//2-125, HEIGHT//2+60, 250, 52),
                "TRANG CHU", mouse)
    else:
        _button(screen, side_pause, "TAM DUNG", mouse)
        _button(screen, side_home, "TRANG CHU", mouse)


def game_action(mouse, paused=False):
    if pygame.Rect(820, 145, 155, 52).collidepoint(mouse):
        return "pause"
    if pygame.Rect(820, 212, 155, 52).collidepoint(mouse):
        return "home"
    return None


def pause_action(mouse):
    # Hỗ trợ cả hai nút giữa màn hình pause và nút cạnh phải nếu còn dùng layout cũ.
    if pygame.Rect(WIDTH//2-125, HEIGHT//2-5, 250, 52).collidepoint(mouse):
        return "resume"
    if pygame.Rect(WIDTH//2-125, HEIGHT//2+60, 250, 52).collidepoint(mouse):
        return "home"
    if pygame.Rect(820, 145, 155, 52).collidepoint(mouse):
        return "resume"
    if pygame.Rect(820, 212, 155, 52).collidepoint(mouse):
        return "home"
    return None


def draw_scores(screen, scores, mouse):
    global INSTRUCTION_BACK_BUTTON
    draw_background(screen)
    panel = pygame.Rect(150, 75, WIDTH-300, HEIGHT-150)
    pygame.draw.rect(screen, PANEL, panel, border_radius=22)
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=22)
    _text(screen, "BANG DIEM", 42, GREEN, (WIDTH//2, 125), True)

    if isinstance(scores, int):
        scores = [{"ten": "Ky luc", "diem": scores}]
    scores = list(scores or [])
    if not scores:
        _text(screen, "Chua co du lieu diem", 22, MUTED, (WIDTH//2, 260))
    else:
        ordered = sorted(
            scores,
            key=lambda item: int(item.get("diem", item.get("score", 0))),
            reverse=True,
        )[:7]
        for index, item in enumerate(ordered):
            name = item.get("ten", item.get("name", "Player"))
            value = item.get("diem", item.get("score", 0))
            _text(screen, f"{index+1}. {name}  -  {value}",
                  20, WHITE, (WIDTH//2, 205 + index*38))
    INSTRUCTION_BACK_BUTTON = pygame.Rect(WIDTH//2-110, HEIGHT-125, 220, 50)
    _button(screen, INSTRUCTION_BACK_BUTTON, "QUAY LAI", mouse, True)


def scores_action(mouse):
    return "home" if INSTRUCTION_BACK_BUTTON.collidepoint(mouse) else None


def draw_game_over(screen, score, mouse, high_score=0, victory=False):
    draw_background(screen)
    heading = "CHIEN THANG!" if victory else "GAME OVER"
    heading_color = GREEN if victory else RED
    _text(screen, heading, 58, heading_color, (WIDTH//2, 155), True)
    panel = pygame.Rect(WIDTH//2-220, 215, 440, 135)
    pygame.draw.rect(screen, PANEL, panel, border_radius=18)
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=18)
    _text(screen, f"DIEM CUA BAN: {score}", 27, WHITE, (WIDTH//2, 260), True)
    _text(screen, f"KY LUC: {high_score}", 24, YELLOW, (WIDTH//2, 310), True)
    again = pygame.Rect(WIDTH//2-220, 405, 200, 58)
    home = pygame.Rect(WIDTH//2+20, 405, 200, 58)
    _button(screen, again, "CHOI LAI", mouse, True)
    _button(screen, home, "TRANG CHU", mouse)
    GAME_OVER_BUTTONS.clear()
    GAME_OVER_BUTTONS.update(replay=again, home=home)


def game_over_action(mouse):
    return next((key for key, rect in GAME_OVER_BUTTONS.items()
                 if rect.collidepoint(mouse)), None)


def draw_level_select(screen, mouse):
    draw_background(screen)
    _text(screen, "CHON DO KHO", 48, GREEN, (WIDTH//2, 135), True)
    _text(screen, "Lua chon cap do de bat dau", 20, MUTED, (WIDTH//2, 185))
    LEVEL_BUTTONS.clear()
    options = (
        (1, "MAN 1 - DE", "Toc do cham, phu hop lam quen"),
        (2, "MAN 2 - TRUNG BINH", "Toc do vua, thu thach hon"),
        (3, "MAN 3 - KHO", "Toc do nhanh, can phan xa tot"),
    )
    for index, (level_id, title, subtitle) in enumerate(options):
        rect = pygame.Rect(WIDTH//2-250, 235+index*95, 500, 72)
        _button(screen, rect, title, mouse, index == 0)
        _text(screen, subtitle, 14, MUTED, (WIDTH//2, rect.bottom+12))
        LEVEL_BUTTONS[level_id] = rect
    back = pygame.Rect(WIDTH//2-100, 535, 200, 48)
    _button(screen, back, "QUAY LAI", mouse)
    LEVEL_BUTTONS["home"] = back


def level_select_action(mouse):
    return next((key for key, rect in LEVEL_BUTTONS.items()
                 if rect.collidepoint(mouse)), None)







