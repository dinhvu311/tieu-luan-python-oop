import pygame  # Nhập thư viện Pygame để xây dựng giao diện trò chơi.

WIDTH, HEIGHT = 1000, 650  # Đặt chiều rộng màn hình là 1000 và chiều cao là 650 pixel.
CELL = 20  # Quy định kích thước mỗi ô lưới là 20 pixel.

BG = (4, 18, 14)  # Khai báo màu nền chính.
PANEL = (7, 35, 25)  # Khai báo màu nền của các bảng.
GREEN = (55, 255, 105)  # Khai báo màu xanh lá sáng.
GREEN_DARK = (16, 115, 61)  # Khai báo màu xanh lá đậm.
WHITE = (240, 255, 245)  # Khai báo màu trắng.
MUTED = (150, 190, 165)  # Khai báo màu chữ xanh nhạt.
RED = (255, 65, 75)  # Khai báo màu đỏ.
YELLOW = (255, 215, 0)  # Khai báo màu vàng.
GRID = (17, 65, 45)  # Khai báo màu đường kẻ lưới.
OBSTACLE = (115, 125, 135)  # Khai báo màu vật cản.

MENU_BUTTONS = {}  # Tạo dictionary lưu vị trí các nút ở menu.
INSTRUCTION_BACK_BUTTON = pygame.Rect(0, 0, 0, 0)  # Tạo nút quay lại ban đầu.
GAME_OVER_BUTTONS = {}  # Tạo dictionary lưu vị trí nút ở màn hình kết thúc.
PAUSE_BUTTONS = {}  # Lưu vị trí nút ở lớp phủ tạm dừng.
SCORES_BACK_BUTTON = pygame.Rect(0, 0, 0, 0)  # Nút quay lại ở bảng điểm.
BOARD = pygame.Rect(20, 70, 960, 560)  # Vùng chơi: 48 cột x 28 hàng.


def _font(size, bold=False):  # Hàm tạo kiểu chữ với kích thước và độ đậm tùy chọn.
    return pygame.font.SysFont("arial", size, bold=bold)  # Sử dụng font Arial.


def _text(screen, value, size, color, center, bold=False):  # Hàm hiển thị chữ lên màn hình.
    image = _font(size, bold).render(str(value), True, color)  # Chuyển nội dung thành hình ảnh chữ.
    rect = image.get_rect(center=center)  # Căn giữa chữ theo tọa độ center.
    screen.blit(image, rect)  # Vẽ chữ lên màn hình.


def _button(screen, rect, label, mouse, primary=False):  # Hàm tạo và vẽ nút bấm.
    hover = rect.collidepoint(mouse)  # Kiểm tra chuột có nằm trên nút không.
    fill = (10, 155, 65) if hover and primary else (  # Chọn màu nền khi rê chuột.
        (12, 65, 43) if hover else ((5, 125, 49) if primary else PANEL))  # Chọn màu theo trạng thái nút.
    border = GREEN if primary or hover else GREEN_DARK  # Chọn màu viền nút.
    pygame.draw.rect(screen, border, rect, border_radius=13)  # Vẽ viền ngoài của nút.
    pygame.draw.rect(screen, fill, rect.inflate(-4, -4), border_radius=11)  # Vẽ nền bên trong nút.
    _text(screen, label, 21, WHITE, rect.center, True)  # Hiển thị chữ ở giữa nút.


def draw_background(screen):  # Hàm vẽ nền màn hình.
    screen.fill(BG)  # Tô toàn bộ màn hình bằng màu nền.
    for x, y in ((25,25),(55,25),(85,25),(25,55),(55,55),  # Duyệt qua tọa độ các ô trang trí.
                 (905,25),(935,25),(965,55),(25,575),(55,605),(925,585)):
        pygame.draw.rect(screen, (8, 65, 38), (x, y, 20, 20), border_radius=3)  # Vẽ ô vuông trang trí.


def draw_menu(screen, mouse):  # Hàm vẽ màn hình menu chính.
    draw_background(screen)  # Gọi hàm vẽ nền.
    _text(screen, "SNAKE GAME", 64, GREEN, (WIDTH//2, 145), True)  # Hiển thị tiêu đề trò chơi.
    _text(screen, "NEON EDITION", 19, MUTED, (WIDTH//2, 194), True)  # Hiển thị tên phiên bản.
    _text(screen, "A GAME OF SKILL & REFLEX", 15, MUTED, (WIDTH//2, 230))  # Hiển thị câu giới thiệu.
    MENU_BUTTONS.clear()  # Xóa các nút cũ trước khi vẽ lại.
    for i, (key, label) in enumerate((("play","CHOI GAME"),  # Duyệt qua danh sách nút menu.
                                      ("help","HUONG DAN"),  # Nút hướng dẫn.
                                      ("scores","BANG DIEM"),  # Nút bảng điểm.
                                      ("quit","THOAT"))):  # Nút thoát.
        rect = pygame.Rect(WIDTH//2-150, 270+i*70, 300, 54)  # Tạo vị trí và kích thước nút.
        _button(screen, rect, label, mouse, i == 0)  # Vẽ nút, nút đầu tiên là nút chính.
        MENU_BUTTONS[key] = rect  # Lưu vị trí nút vào dictionary.


def menu_action(mouse):  # Hàm xác định nút menu được nhấn.
    return next((key for key, rect in MENU_BUTTONS.items()  # Duyệt qua các nút đã lưu.
                 if rect.collidepoint(mouse)), None)  # Trả về tên nút nếu chuột nằm trong nút, nếu không trả None.


def draw_instructions(screen, mouse):  # Hàm vẽ màn hình hướng dẫn.
    global INSTRUCTION_BACK_BUTTON  # Cho phép thay đổi biến nút quay lại bên ngoài hàm.
    draw_background(screen)  # Vẽ nền màn hình.
    panel = pygame.Rect(95, 65, WIDTH-190, HEIGHT-130)  # Tạo bảng chứa nội dung hướng dẫn.
    pygame.draw.rect(screen, PANEL, panel, border_radius=22)  # Vẽ nền bảng hướng dẫn.
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=22)  # Vẽ viền bảng.
    _text(screen, "HUONG DAN", 42, GREEN, (WIDTH//2, 125), True)  # Hiển thị tiêu đề hướng dẫn.
    lines = ("DI CHUYEN: Phim mui ten hoac W, A, S, D.",  # Hướng dẫn sử dụng phím di chuyển.
             "MUC TIEU: An thuc an de tang chieu dai va diem so.",  # Hướng dẫn mục tiêu trò chơi.
             "LUU Y: Tranh va vao tuong, vat can va than ran.",  # Nhắc tránh va chạm.
             "TAM DUNG: Nhan P hoac ESC trong luc choi.")  # Hướng dẫn tạm dừng.
    for i, line in enumerate(lines):  # Duyệt qua từng dòng hướng dẫn.
        _text(screen, line, 22, WHITE, (WIDTH//2, 225+i*58))  # Hiển thị từng dòng.
    INSTRUCTION_BACK_BUTTON = pygame.Rect(WIDTH//2-110, HEIGHT-115, 220, 48)  # Tạo nút quay lại.
    _button(screen, INSTRUCTION_BACK_BUTTON, "QUAY LAI", mouse, True)  # Vẽ nút quay lại.


def instructions_action(mouse):  # Hàm kiểm tra nút quay lại ở màn hình hướng dẫn.
    return "home" if INSTRUCTION_BACK_BUTTON.collidepoint(mouse) else None  # Trả home nếu nhấn nút, ngược lại trả None.


def _cell(pos):  # Đổi tọa độ ô (cột, hàng) sang hình chữ nhật trên màn hình.
    return pygame.Rect(BOARD.x + pos[0]*CELL, BOARD.y + pos[1]*CELL, CELL, CELL)


def draw_game(screen, snake, food, score, obstacles=(), level=1, elapsed=0,
              special_food=None, paused=False, mouse=(0, 0)):  # Vẽ màn hình đang chơi.
    screen.fill(BG)  # Xóa khung hình cũ.
    seconds = int(elapsed)  # Thời gian chơi tính bằng giây.
    for x, label in ((110, f"DIEM: {score}"), (500, f"MAN: {level}"),
                     (880, f"TIME: {seconds//60:02}:{seconds%60:02}")):  # Thanh thông tin.
        _text(screen, label, 24, GREEN, (x, 36), True)
    pygame.draw.rect(screen, PANEL, BOARD)  # Nền vùng chơi.
    for x in range(BOARD.x, BOARD.right + 1, CELL):  # Kẻ lưới dọc.
        pygame.draw.line(screen, GRID, (x, BOARD.y), (x, BOARD.bottom))
    for y in range(BOARD.y, BOARD.bottom + 1, CELL):  # Kẻ lưới ngang.
        pygame.draw.line(screen, GRID, (BOARD.x, y), (BOARD.right, y))
    for pos in obstacles:  # Vẽ vật cản.
        pygame.draw.rect(screen, OBSTACLE, _cell(pos).inflate(-2, -2), border_radius=3)
    if food is not None:  # Vẽ thức ăn thường.
        pygame.draw.circle(screen, RED, _cell(food).center, CELL//2 - 2)
    if special_food is not None:  # Vẽ thức ăn đặc biệt nếu có.
        pygame.draw.circle(screen, YELLOW, _cell(special_food).center, CELL//2 - 1)
    for i, pos in enumerate(snake):  # Phần tử đầu tiên là đầu rắn.
        pygame.draw.rect(screen, GREEN if i == 0 else GREEN_DARK,
                         _cell(pos).inflate(-2, -2), border_radius=6)
    PAUSE_BUTTONS.clear()  # Chỉ có nút khi đang tạm dừng.
    if paused:  # Vẽ lớp tạm dừng.
        panel = pygame.Rect(WIDTH//2-180, 200, 360, 250)
        pygame.draw.rect(screen, BG, panel, border_radius=20)
        _text(screen, "TAM DUNG", 36, YELLOW, (WIDTH//2, 245), True)
        for i, (key, label) in enumerate((("resume", "TIEP TUC"), ("home", "VE MENU"))):
            rect = pygame.Rect(WIDTH//2-120, 290+i*68, 240, 50)  # Vẽ và nhận click cùng tọa độ.
            _button(screen, rect, label, mouse, i == 0)
            PAUSE_BUTTONS[key] = rect


def pause_action(mouse):  # Trả về "resume", "home" hoặc None.
    return next((k for k, r in PAUSE_BUTTONS.items() if r.collidepoint(mouse)), None)


def draw_game_over(screen, score, mouse, high_score=0):  # Vẽ màn hình kết thúc.
    draw_background(screen)
    _text(screen, "GAME OVER", 64, RED, (WIDTH//2, 160), True)
    _text(screen, f"DIEM CUA BAN: {score}", 30, WHITE, (WIDTH//2, 250), True)
    _text(screen, f"DIEM CAO NHAT: {max(score, high_score)}", 22, YELLOW, (WIDTH//2, 300))
    GAME_OVER_BUTTONS.clear()
    for i, (key, label) in enumerate((("replay", "CHOI LAI"), ("home", "VE MENU"))):
        rect = pygame.Rect(WIDTH//2-150, 370+i*70, 300, 54)
        _button(screen, rect, label, mouse, i == 0)
        GAME_OVER_BUTTONS[key] = rect


def game_over_action(mouse):  # Trả về "replay", "home" hoặc None.
    return next((k for k, r in GAME_OVER_BUTTONS.items() if r.collidepoint(mouse)), None)


def draw_scores(screen, scores, mouse):  # scores là danh sách số điểm.
    global SCORES_BACK_BUTTON
    draw_background(screen)
    panel = pygame.Rect(250, 65, 500, HEIGHT-130)
    pygame.draw.rect(screen, PANEL, panel, border_radius=22)
    pygame.draw.rect(screen, GREEN_DARK, panel, 2, border_radius=22)
    _text(screen, "BANG DIEM", 42, GREEN, (WIDTH//2, 125), True)
    top = sorted(scores, reverse=True)[:5]  # Lấy 5 điểm cao nhất.
    if not top:
        _text(screen, "CHUA CO DIEM", 22, MUTED, (WIDTH//2, 300))
    for i, value in enumerate(top):
        _text(screen, f"{i+1}.   {value} diem", 26, WHITE, (WIDTH//2, 200+i*56))
    SCORES_BACK_BUTTON = pygame.Rect(WIDTH//2-110, HEIGHT-115, 220, 48)
    _button(screen, SCORES_BACK_BUTTON, "QUAY LAI", mouse, True)


def scores_action(mouse):  # Kiểm tra nút quay lại.
    return "home" if SCORES_BACK_BUTTON.collidepoint(mouse) else None


