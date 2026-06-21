"""
data_structures/linked_list.py
Danh sách liên kết đơn – tự cài đặt, KHÔNG dùng list/dict có sẵn của Python.
Đây là cấu trúc lưu trữ CHÍNH của toàn bộ hệ thống.
"""


class Node:
    """Nút đơn trong danh sách liên kết"""
    def __init__(self, data):
        self.data = data
        self.next = None  # trỏ tới nút kế tiếp


class LinkedList:
    """
    Danh sách liên kết đơn tổng quát.
    Lưu bất kỳ đối tượng nào (Doctor, Patient, Appointment, …).
    """

    def __init__(self):
        self.head  = None
        self._size = 0

    # ------------------------------------------------------------------ #
    #  Thuộc tính                                                          #
    # ------------------------------------------------------------------ #
    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    # ------------------------------------------------------------------ #
    #  Thêm phần tử                                                        #
    # ------------------------------------------------------------------ #
    def append(self, data):
        """Thêm vào cuối – O(n)"""
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = new_node
        self._size += 1

    def prepend(self, data):
        """Thêm vào đầu – O(1)"""
        new_node      = Node(data)
        new_node.next = self.head
        self.head     = new_node
        self._size   += 1

    def insert_at(self, index, data):
        """Chèn tại vị trí index (0-based)"""
        if index < 0 or index > self._size:
            raise IndexError(f"Chỉ số {index} ngoài phạm vi (size={self._size})")
        if index == 0:
            self.prepend(data)
            return
        new_node = Node(data)
        cur = self.head
        for _ in range(index - 1):
            cur = cur.next
        new_node.next = cur.next
        cur.next      = new_node
        self._size   += 1

    # ------------------------------------------------------------------ #
    #  Lấy phần tử                                                         #
    # ------------------------------------------------------------------ #
    def get_at(self, index):
        """Lấy phần tử tại index – O(n)"""
        if index < 0 or index >= self._size:
            raise IndexError(f"Chỉ số {index} ngoài phạm vi (size={self._size})")
        cur = self.head
        for _ in range(index):
            cur = cur.next
        return cur.data

    # ------------------------------------------------------------------ #
    #  Xoá phần tử                                                         #
    # ------------------------------------------------------------------ #
    def remove_at(self, index):
        """Xoá tại index, trả về data đã xoá"""
        if index < 0 or index >= self._size:
            raise IndexError(f"Chỉ số {index} ngoài phạm vi")
        if index == 0:
            removed   = self.head.data
            self.head = self.head.next
            self._size -= 1
            return removed
        cur = self.head
        for _ in range(index - 1):
            cur = cur.next
        removed       = cur.next.data
        cur.next      = cur.next.next
        self._size   -= 1
        return removed

    def remove_by_attr(self, attr, value):
        """Xoá phần tử đầu tiên có obj.attr == value. Trả True nếu xoá được."""
        if self.head is None:
            return False
        if getattr(self.head.data, attr, None) == value:
            self.head  = self.head.next
            self._size -= 1
            return True
        cur = self.head
        while cur.next:
            if getattr(cur.next.data, attr, None) == value:
                cur.next   = cur.next.next
                self._size -= 1
                return True
            cur = cur.next
        return False

    # ------------------------------------------------------------------ #
    #  Tìm kiếm                                                            #
    # ------------------------------------------------------------------ #
    def find_by_attr(self, attr, value):
        """Trả về đối tượng đầu tiên có obj.attr == value, hoặc None"""
        cur = self.head
        while cur:
            if getattr(cur.data, attr, None) == value:
                return cur.data
            cur = cur.next
        return None

    def find_all_by_attr(self, attr, value):
        """Trả về LinkedList chứa tất cả đối tượng có obj.attr == value"""
        result = LinkedList()
        cur = self.head
        while cur:
            if getattr(cur.data, attr, None) == value:
                result.append(cur.data)
            cur = cur.next
        return result

    def find_all_contains(self, attr, substring):
        """Tìm các phần tử có obj.attr chứa substring (case-insensitive)"""
        result = LinkedList()
        cur = self.head
        while cur:
            val = str(getattr(cur.data, attr, ""))
            if substring.lower() in val.lower():
                result.append(cur.data)
            cur = cur.next
        return result

    def count_by_attr(self, attr, value):
        """Đếm số phần tử có obj.attr == value"""
        count = 0
        cur = self.head
        while cur:
            if getattr(cur.data, attr, None) == value:
                count += 1
            cur = cur.next
        return count

    # ------------------------------------------------------------------ #
    #  Cập nhật                                                            #
    # ------------------------------------------------------------------ #
    def update_by_attr(self, attr, value, new_data):
        """Thay thế phần tử đầu tiên có obj.attr == value bằng new_data"""
        cur = self.head
        while cur:
            if getattr(cur.data, attr, None) == value:
                cur.data = new_data
                return True
            cur = cur.next
        return False

    # ------------------------------------------------------------------ #
    #  Tiện ích                                                            #
    # ------------------------------------------------------------------ #
    def to_python_list(self):
        """Chuyển sang list Python — CHỈ dùng khi ghi/đọc JSON"""
        result = []
        cur = self.head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.data
            cur = cur.next

    def __str__(self):
        parts = [str(item) for item in self]
        return " → ".join(parts) if parts else "(rỗng)"
