"""
storage/json_handler.py – Đọc / ghi dữ liệu JSON
Đây là tầng DUY NHẤT được phép chuyển đổi giữa LinkedList ↔ file text.
"""

import json
import os

from data_structures.linked_list import LinkedList


class JsonHandler:
    """Quản lý đọc/ghi file JSON cho một loại đối tượng (doctors, patients, …)"""

    def __init__(self, filepath: str, model_class):
        """
        filepath    : đường dẫn file JSON
        model_class : lớp có static method from_dict() và method to_dict()
        """
        self.filepath    = filepath
        self.model_class = model_class
        self._ensure_file()

    # ------------------------------------------------------------------ #
    def _ensure_file(self):
        """Tạo file JSON rỗng nếu chưa tồn tại"""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------ #
    def load(self) -> LinkedList:
        """
        Đọc toàn bộ dữ liệu từ file JSON.
        Trả về LinkedList chứa các đối tượng model_class.
        """
        linked = LinkedList()
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                raw_list = json.load(f)      # raw_list là list Python (chỉ dùng ở đây)
            for item_dict in raw_list:
                obj = self.model_class.from_dict(item_dict)
                linked.append(obj)
        except (json.JSONDecodeError, FileNotFoundError):
            pass   # File rỗng hoặc lỗi → trả về LinkedList rỗng
        return linked

    # ------------------------------------------------------------------ #
    def save(self, linked_list: LinkedList):
        """
        Lưu toàn bộ LinkedList xuống file JSON.
        Chuyển sang list Python CHỈ để json.dump.
        """
        raw_list = []
        for obj in linked_list:
            raw_list.append(obj.to_dict())
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(raw_list, f, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------ #
    def generate_id(self, linked_list: LinkedList, prefix: str,
                    id_attr: str) -> str:
        """
        Tự động sinh ID mới theo dạng PREFIX + số thứ tự 3 chữ số.
        Ví dụ: prefix="BS", id_attr="doctor_id" → "BS001", "BS002", …
        Tìm số lớn nhất hiện có rồi +1.
        """
        max_num = 0
        for obj in linked_list:
            raw_id = getattr(obj, id_attr, "")
            # Tách phần số ra khỏi prefix
            num_part = raw_id.replace(prefix, "")
            if num_part.isdigit():
                num = int(num_part)
                if num > max_num:
                    max_num = num
        return f"{prefix}{str(max_num + 1).zfill(3)}"
