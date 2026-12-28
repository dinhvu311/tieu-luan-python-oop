"""Xử lý một bước di chuyển của rắn."""


def _as_xy(position):
    """Đọc tọa độ từ tuple, list hoặc đối tượng có x và y."""
    if isinstance(position, (tuple, list)) and len(position) == 2:
        x, y = position
    elif hasattr(position, "x") and hasattr(position, "y"):
        x, y = position.x, position.y
    else:
        raise TypeError("Tọa độ phải có hai thành phần x, y.")

    for value in (x, y):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("Tọa độ x, y phải là số nguyên.")
    return x, y


def move_one_step(snake, board, food=None):
    """Di chuyển một ô và trả về (lý do va chạm, thức ăn đã ăn).

    snake.body bắt đầu từ đầu rắn và kết thúc ở đuôi.
    snake.direction là hướng (dx, dy) dùng cho bước này.
    snake.advance(next_head, grow) cập nhật thân sau bước hợp lệ.
    food.apply_effect() chỉ trả thông tin, có khóa "grow" dạng bool.
    """
    body = snake.body
    if not body:
        raise ValueError("Thân rắn phải có ít nhất một ô.")

    head_x, head_y = _as_xy(body[0])
    dx, dy = _as_xy(snake.direction)
    if abs(dx) + abs(dy) != 1:
        raise ValueError("Rắn phải đi đúng một ô theo chiều ngang hoặc dọc.")
    next_head = (head_x + dx, head_y + dy)

    eaten_food = None
    grow = False
    if food is not None and next_head == _as_xy(food.position):
        eaten_food = food
        grow = food.apply_effect()["grow"]

    collision = board.collision_reason(next_head, body, grow=grow)
    if collision is not None:
        return collision, None

    snake.advance(next_head, grow)
    return None, eaten_food
