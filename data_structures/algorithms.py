"""
data_structures/algorithms.py
Thuật toán sắp xếp & tìm kiếm cho LinkedList.
"""


# ====================================================================== #
#  SẮP XẾP   #
# ====================================================================== #

def bubble_sort(linked_list, attr, reverse=False):
    """
    Sắp xếp nổi bọt danh sách liên kết theo thuộc tính attr.
    reverse=False → tăng dần; reverse=True → giảm dần.
    """
    if linked_list.is_empty() or len(linked_list) == 1:
        return

    n = len(linked_list)
    for i in range(n - 1):
        swapped = False
        cur = linked_list.head
        for _ in range(n - 1 - i):
            val_a = getattr(cur.data, attr, None)
            val_b = getattr(cur.next.data, attr, None)
            should_swap = (val_a > val_b) if not reverse else (val_a < val_b)
            if should_swap:
                cur.data, cur.next.data = cur.next.data, cur.data
                swapped = True
            cur = cur.next
        if not swapped:   # Đã sắp xếp xong sớm
            break

# ====================================================================== #
#  TÌM KIẾM                                                               #
# ====================================================================== #

def linear_search_all(linked_list, attr, value):
    """Tìm tất cả phần tử có obj.attr == value. Trả về list Python (để hiển thị)."""
    results = []
    cur = linked_list.head
    while cur:
        if getattr(cur.data, attr, None) == value:
            results.append(cur.data)
        cur = cur.next
    return results


def linear_search_contains(linked_list, attr, substring):
    """Tìm tất cả phần tử có obj.attr chứa substring (không phân biệt hoa/thường)."""
    results = []
    cur = linked_list.head
    while cur:
        val = str(getattr(cur.data, attr, ""))
        if substring.lower() in val.lower():
            results.append(cur.data)
        cur = cur.next
    return results


# ====================================================================== #
#  THỐNG KÊ                                                               #
# ====================================================================== #

def count_occurrences(linked_list, attr):
    """
    Đếm số lần xuất hiện của từng giá trị attr.
    Trả về list các tuple (value, count) sắp theo count giảm dần.
    Tự cài đặt – KHÔNG dùng dict/Counter.
    """
    keys   = []   # lưu giá trị đã gặp
    counts = []   # lưu số lần tương ứng

    for obj in linked_list:
        val = getattr(obj, attr, None)
        # Tìm xem val đã có chưa (tìm tuyến tính)
        found = False
        for i in range(len(keys)):
            if keys[i] == val:
                counts[i] += 1
                found = True
                break
        if not found:
            keys.append(val)
            counts.append(1)

    # Sắp xếp nổi bọt giảm dần theo count
    n = len(counts)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if counts[j] < counts[j + 1]:
                counts[j], counts[j + 1] = counts[j + 1], counts[j]
                keys[j],   keys[j + 1]   = keys[j + 1],   keys[j]

    result = []
    for i in range(n):
        result.append((keys[i], counts[i]))
    return result
