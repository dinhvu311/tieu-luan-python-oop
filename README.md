# Snake Adventure

Đề tài 1 môn Lập trình Python, lớp CNTT K26. Snake Adventure là game rắn săn mồi 2D chạy offline bằng Pygame. Người chơi điều khiển rắn trên lưới, ăn mồi, tránh va chạm và vượt qua ba màn.

## Cài và chạy trên Windows

Bản game đã được kiểm tra với Python 3.12 và Pygame 2.6.1. Tải [mã nguồn nhánh main](https://github.com/dinhvu311/tieu-luan-python-oop/archive/refs/heads/main.zip), giải nén, rồi mở CMD tại thư mục có `main.py`.

Nếu máy dùng Python Install Manager và chưa có Python 3.12, cài bằng `py install 3.12`. Dùng lệnh đầu để cài Pygame và lệnh thứ hai để mở game.

```bat
py -3.12 -m pip install --only-binary=:all: pygame==2.6.1
py -3.12 main.py
```

Pygame chỉ cần cài một lần cho Python 3.12. Lần sau mở game bằng `py -3.12 main.py`.

## Cách chơi

- Dùng **WASD** hoặc **các phím mũi tên** để đổi hướng. Rắn tự tiến theo hướng hiện tại. Bấm **P** hoặc **Esc** để tạm dừng hoặc tiếp tục.
- Va vào tường, thân rắn hoặc chướng ngại vật thì kết thúc lượt chơi.
- Mỗi lúc có một món ăn ở ô trống. Mồi vàng hết hạn sẽ được thay bằng món mới.

| Thức ăn | Tác dụng | Xác suất khi sinh mồi |
| --- | --- | ---: |
| Thường | Cộng 10 điểm và rắn dài thêm 1 ô | 75% |
| Vàng | Cộng 50 điểm. Biến mất sau 5 giây nếu chưa được ăn | 15% |
| Làm chậm | Tăng thời gian mỗi bước lên 1,5 lần trong 5 giây | 10% |

Bàn chơi có kích thước **20 × 16 ô**.

| Màn | Thời gian mỗi bước | Vật cản | Mốc điểm |
| --- | ---: | ---: | --- |
| 1 — Dễ | 180 ms | 0 | Từ 50 điểm chuyển sang màn 2 |
| 2 — Trung bình | 145 ms | 6 | Từ 120 điểm chuyển sang màn 3 |
| 3 — Khó | 110 ms | 12 | Từ 200 điểm đạt điều kiện thắng |

## Chế độ chơi và luật thắng đã chốt

**Tình trạng tích hợp.** Trên `main` tại commit [`9dfeb65`](https://github.com/dinhvu311/tieu-luan-python-oop/commit/9dfeb652c2127f9a302c5aa267d18a56ea4dffe4), nút Chơi mở màn chọn mức bắt đầu và ván kết thúc ngay khi đạt mốc thắng. Các quy tắc dưới đây là thiết kế nhóm đã thống nhất để tích hợp.

- **Chơi chính thức** — Bắt đầu ở màn 1. Khi chuyển màn, giữ tổng điểm, đặt rắn ở vị trí xuất phát, sinh mồi mới và xóa hiệu ứng cũ. Điểm kỷ lục lấy từ các ván chính thức.
- **Luyện tập** — Chọn một màn để luyện. Rắn ở màn đã chọn khi vượt các mốc điểm. Điểm luyện chỉ hiển thị trong ván.
- **YOU WIN** — Ở màn 3, đạt từ 200 điểm thì tạm dừng ván và hiện hai lựa chọn **Dừng và lưu điểm** hoặc **Chơi tiếp**.
- **Chơi tiếp sau YOU WIN** — Giữ nguyên điểm, thân rắn và thời gian hiệu ứng còn lại. Rắn và đồng hồ đứng yên cho tới khi người chơi chọn hướng an toàn. Nếu kẹt, cho dừng và lưu điểm hoặc dời cả thân rắn tới vùng an toàn, giữ nguyên chiều dài. Nếu va chạm sau khi chơi tiếp, kết thúc lượt và lưu điểm cuối với kết quả đã thắng.
- **Kín bàn** — Khi rắn chiếm hết ô đi được, báo thắng hẳn và kết thúc ván. Lưu điểm nếu đây là ván chính thức.

## Cấu trúc mã nguồn

| Phần | Trách nhiệm |
| --- | --- |
| `main.py` | Điểm vào của chương trình, khởi chạy `GameController` |
| `core/` | `Snake`, `Board` và `move_one_step()` để xử lý một bước di chuyển |
| `mechanics/` | Các lớp thức ăn, cấu hình màn chơi, sinh mồi và `GameRules` |
| `interface/` | Vòng lặp Pygame, giao diện, điều phối ván và `ScoreManager` |
| `data/high_score.json` | Lịch sử và kỷ lục lưu trên máy |
| `tests/` | Kiểm thử Board và GameController |

`GameController` nhận điều khiển, gọi `move_one_step()`, chuyển kết quả cho `GameRules` rồi cập nhật giao diện. Các lớp `NormalFood`, `GoldenFood` và `SpecialFood` cùng kế thừa `Food` và ghi đè `apply_effect()` để trả tác dụng riêng.

## Chạy kiểm thử

```bat
py -3.12 -m unittest discover -s tests -v
```
