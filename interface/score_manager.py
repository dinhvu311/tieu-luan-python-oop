"""Quản lý điểm số và kỷ lục Snake Adventure."""

import json
from pathlib import Path

FILE_DIEM = Path(file).resolve().parent.parent / "scores.json"


def doc_diem():
    """Đọc dữ liệu điểm từ JSON."""
    if not FILE_DIEM.exists():
        return {"lich_su": [], "ky_luc": 0}

    try:
        with open(FILE_DIEM, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Dữ liệu điểm không hợp lệ.")

        data.setdefault("lich_su", [])
        data.setdefault("ky_luc", 0)

        return data

    except (json.JSONDecodeError, OSError, ValueError):
        return {"lich_su": [], "ky_luc": 0}


def luu_diem(data):
    """Lưu dữ liệu điểm vào JSON."""
    FILE_DIEM.parent.mkdir(parents=True, exist_ok=True)

    with open(FILE_DIEM, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def cap_nhat_diem(ten, diem):
    """Lưu kết quả một ván chơi."""
    if not isinstance(diem, int) or isinstance(diem, bool) or diem < 0:
        raise ValueError("Điểm phải là số nguyên không âm.")

    data = doc_diem()

    ket_qua = {
        "ten": str(ten).strip() or "Người chơi",
        "diem": diem
    }

    data["lich_su"].append(ket_qua)

    if diem > data["ky_luc"]:
        data["ky_luc"] = diem

    luu_diem(data)
    return data["ky_luc"]


def lay_ky_luc():
    """Trả về điểm kỷ lục cao nhất."""
    return doc_diem()["ky_luc"]


def lay_lich_su():
    """Trả về lịch sử chơi."""
    return doc_diem()["lich_su"]


def hien_thi_diem():
    """Hiển thị bảng điểm."""
    data = doc_diem()

    print("\n===== BẢNG ĐIỂM =====")
    print("Kỷ lục cao nhất:", data["ky_luc"])
    print("\nLịch sử chơi:")

    for ket_qua in data["lich_su"]:
        print(
            "Tên:", ket_qua["ten"],
            "- Điểm:", ket_qua["diem"]
        )
