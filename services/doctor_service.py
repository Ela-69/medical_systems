"""
services/doctor_service.py – Nghiệp vụ quản lý Bác sĩ
"""

from config import DOCTORS_FILE, SLOT_DURATION_MINUTES, DAY_NAMES
from models.doctor import Doctor, WorkingSlot
from storage.json_handler import JsonHandler
from data_structures.linked_list import LinkedList
from data_structures.algorithms import bubble_sort, linear_search_contains


class DoctorService:
    """
    Quản lý toàn bộ nghiệp vụ liên quan đến Bác sĩ.
    Dữ liệu được lưu trong LinkedList; ghi/đọc qua JsonHandler.
    """

    def __init__(self):
        self._handler = JsonHandler(DOCTORS_FILE, Doctor)
        self._doctors: LinkedList = self._handler.load()

    # ------------------------------------------------------------------ #
    #  CRUD                                                              #
    # ------------------------------------------------------------------ #
    def add_doctor(self, name: str, specialty: str,
                   phone: str, email: str = "") -> Doctor:
        """Thêm bác sĩ mới, tự sinh ID"""
        new_id = self._handler.generate_id(self._doctors, "BS", "doctor_id")
        doc    = Doctor(new_id, name, specialty, phone, email)
        self._doctors.append(doc)
        self._save()
        return doc

    def get_all_doctors(self) -> LinkedList:
        return self._doctors

    def get_doctor_by_id(self, doctor_id: str):
        return self._doctors.find_by_attr("doctor_id", doctor_id)

    def update_doctor(self, doctor_id: str, **kwargs) -> bool:
        """Cập nhật thông tin bác sĩ theo các trường trong kwargs"""
        doc = self.get_doctor_by_id(doctor_id)
        if doc is None:
            return False
        for key, val in kwargs.items():
            if hasattr(doc, key):
                setattr(doc, key, val)
        self._save()
        return True

    def delete_doctor(self, doctor_id: str) -> bool:
        removed = self._doctors.remove_by_attr("doctor_id", doctor_id)
        if removed:
            self._save()
        return removed

    def search_by_name(self, keyword: str) -> list:
        """Tìm bác sĩ theo tên (tìm kiếm tuyến tính, không phân biệt hoa/thường)"""
        return linear_search_contains(self._doctors, "name", keyword)

    def get_by_specialty(self, specialty: str) -> list:
        """Lọc bác sĩ theo chuyên khoa"""
        return linear_search_contains(self._doctors, "specialty", specialty)

    # ------------------------------------------------------------------ #
    #  Quản lý khung giờ làm việc                                        #
    # ------------------------------------------------------------------ #
    def add_working_slot(self, doctor_id: str,
                         day_of_week: int,
                         start_time: str, end_time: str) -> bool:
        doc = self.get_doctor_by_id(doctor_id)
        if doc is None:
            return False
        ws = WorkingSlot(day_of_week, start_time, end_time)
        doc.working_slots.append(ws)
        self._save()
        return True

    def remove_working_slot(self, doctor_id: str,
                            day_of_week: int, start_time: str) -> bool:
        doc = self.get_doctor_by_id(doctor_id)
        if doc is None:
            return False
        for i, ws in enumerate(doc.working_slots):
            if ws.day_of_week == day_of_week and ws.start_time == start_time:
                doc.working_slots.pop(i)
                self._save()
                return True
        return False

    # ------------------------------------------------------------------ #
    #  Sinh danh sách khung giờ trống trong ngày                         #
    # ------------------------------------------------------------------ #
    def generate_time_slots(self, doctor_id: str, date: str,
                            booked_slots: list) -> list:
        """
        Sinh tất cả khung giờ trống của bác sĩ trong ngày date.
        date       : "DD/MM/YYYY"
        booked_slots: list các "HH:MM" đã được đặt trong ngày đó

        Trả về list[str] các khung giờ còn trống.
        """
        doc = self.get_doctor_by_id(doctor_id)
        if doc is None:
            return []

        # Xác định thứ trong tuần (0=Thứ Hai)
        day_of_week = self._date_to_weekday(date)

        all_slots  = []
        work_slots = doc.get_slots_for_day(day_of_week)

        for ws in work_slots:
            slots = self._expand_slots(ws.start_time, ws.end_time)
            for s in slots:
                all_slots.append(s)

        # Lọc các slot đã bị đặt (tìm tuyến tính)
        free_slots = []
        for slot in all_slots:
            taken = False
            for b in booked_slots:
                if b == slot:
                    taken = True
                    break
            if not taken:
                free_slots.append(slot)
        return free_slots

    # ------------------------------------------------------------------ #
    #  Hiện thị                                                          #
    # ------------------------------------------------------------------ #
    def print_all(self):
        if self._doctors.is_empty():
            print("  (Chưa có bác sĩ nào)")
            return
        bubble_sort(self._doctors, "specialty")
        for doc in self._doctors:
            print(f"  {doc}")

    def print_detail(self, doctor_id: str):
        doc = self.get_doctor_by_id(doctor_id)
        if doc is None:
            print("  Không tìm thấy bác sĩ.")
            return
        print(f"\n  ── Thông tin bác sĩ ──")
        print(f"  Mã BS   : {doc.doctor_id}")
        print(f"  Họ tên  : {doc.name}")
        print(f"  Chuyên khoa: {doc.specialty}")
        print(f"  SĐT     : {doc.phone}")
        print(f"  Email   : {doc.email or '(chưa có)'}")
        print(f"  Lịch làm việc:")
        if not doc.working_slots:
            print("    (Chưa cấu hình)")
        for ws in doc.working_slots:
            print(f"    • {ws}")

    # ------------------------------------------------------------------ #
    #  Nội bộ                                                            #
    # ------------------------------------------------------------------ #
    def _save(self):
        self._handler.save(self._doctors)

    @staticmethod
    def _date_to_weekday(date_str: str) -> int:
        """Chuyển 'DD/MM/YYYY' thành số thứ (0=Thứ Hai … 6=Chủ Nhật)"""
        parts = date_str.split("/")
        d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        # Zeller's congruence: Thuật toán tính thứ trong tuần
        if m < 3:
            m += 12
            y -= 1
        k = y % 100
        j = y // 100
        h = (d + (13 * (m + 1)) // 5 + k + k // 4 + j // 4 - 2 * j) % 7
        # h: 0=Sat,1=Sun,2=Mon,…,6=Fri  → chuyển sang 0=Mon…6=Sun
        day_map = {0: 5, 1: 6, 2: 0, 3: 1, 4: 2, 5: 3, 6: 4}
        return day_map[h]

    @staticmethod
    def _expand_slots(start: str, end: str) -> list:
        """
        Tạo danh sách khung giờ từ start đến end theo SLOT_DURATION_MINUTES.
        Ví dụ: "08:00", "10:00" → ["08:00", "08:30", "09:00", "09:30"]
        """
        slots = []
        sh, sm = map(int, start.split(":"))
        eh, em = map(int, end.split(":"))
        cur_min = sh * 60 + sm
        end_min = eh * 60 + em
        while cur_min < end_min:
            hh = cur_min // 60
            mm = cur_min % 60
            slots.append(f"{hh:02d}:{mm:02d}")
            cur_min += SLOT_DURATION_MINUTES
        return slots
