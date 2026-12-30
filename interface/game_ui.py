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

