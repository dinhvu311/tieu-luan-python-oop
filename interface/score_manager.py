"""Quản lý điểm số và kỷ lục Snake Adventure."""
import json
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SCORE_FILE = BASE_DIR / "data" / "high_score.json"

class ScoreManager:
    """Quản lý đọc/ghi lịch sử và điểm kỷ lục của người chơi."""

    def __init__(self, file_path: Path | str | None = None):
        self.file_path = Path(file_path) if file_path is not None else DEFAULT_SCORE_FILE

    def doc_diem(self):
        """Đọc dữ liệu điểm từ JSON."""
        if not self.file_path.exists():
            return {"lich_su": [], "ky_luc": 0}

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("Dữ liệu điểm không hợp lệ.")

            data.setdefault("lich_su", [])
            data.setdefault("ky_luc", 0)

            if not isinstance(data["lich_su"], list):
                data["lich_su"] = []

            if not isinstance(data["ky_luc"], int) or isinstance(data["ky_luc"], bool):
                data["ky_luc"] = 0

            return data

        except (json.JSONDecodeError, OSError, ValueError):
            return {"lich_su": [], "ky_luc": 0}

    def luu_diem(self, data):
        """Lưu dữ liệu điểm vào JSON."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def cap_nhat_diem(self, ten, diem):
        """Lưu kết quả một ván chơi và trả về kỷ lục hiện tại."""
        if not isinstance(diem, int) or isinstance(diem, bool) or diem < 0:
            raise ValueError("Điểm phải là số nguyên không âm.")

        data = self.doc_diem()

        ket_qua = {
            "ten": str(ten).strip() or "Người chơi",
            "diem": diem,
        }

        data["lich_su"].append(ket_qua)

        if diem > data["ky_luc"]:
            data["ky_luc"] = diem

        self.luu_diem(data)
        return data["ky_luc"]

    def lay_ky_luc(self):
        """Trả về điểm kỷ lục cao nhất."""
        return self.doc_diem()["ky_luc"]

    def lay_lich_su(self):
        """Trả về lịch sử chơi."""
        return self.doc_diem()["lich_su"]

    def hien_thi_diem(self):
        """Hiển thị bảng điểm."""
        data = self.doc_diem()

        print("\n===== BẢNG ĐIỂM =====")
        print("Kỷ lục cao nhất:", data["ky_luc"])
        print("\nLịch sử chơi:")

        for ket_qua in data["lich_su"]:
            print("Tên:", ket_qua["ten"], "- Điểm:", ket_qua["diem"])


# Instance mặc định & hàm tương thích ngược cho code cũ
_default_manager = ScoreManager()


def doc_diem():
    return _default_manager.doc_diem()

def luu_diem(data):
    return _default_manager.luu_diem(data)

def cap_nhat_diem(ten, diem):
    return _default_manager.cap_nhat_diem(ten, diem)

def lay_ky_luc():
    return _default_manager.lay_ky_luc()

def lay_lich_su():
    return _default_manager.lay_lich_su()

def hien_thi_diem():
    return _default_manager.hien_thi_diem()
