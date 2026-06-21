"""
models/doctor.py – Model Bác sĩ & Khung giờ làm việc
"""
from config import DAY_NAMES


class WorkingSlot:
    """
    Khung giờ làm việc của bác sĩ trong một ngày trong tuần.
    Ví dụ: Thứ Hai, 08:00 – 12:00
    """

    def __init__(self, day_of_week: int, start_time: str, end_time: str):
        # day_of_week: 0=Thứ Hai … 6=Chủ Nhật
        self.day_of_week = day_of_week
        self.start_time  = start_time   # "HH:MM"
        self.end_time    = end_time     # "HH:MM"

    def to_dict(self):
        return {
            "day_of_week": self.day_of_week,
            "start_time":  self.start_time,
            "end_time":    self.end_time
        }

    @staticmethod
    def from_dict(d):
        return WorkingSlot(d["day_of_week"], d["start_time"], d["end_time"])

    def __str__(self):
        day = DAY_NAMES.get(self.day_of_week, f"Ngày {self.day_of_week}")
        return f"{day}: {self.start_time} – {self.end_time}"


class Doctor:
    """
    Thông tin bác sĩ.
    working_slots lưu các WorkingSlot bằng Python list CHỈ trong object
    (lớp ngoài dùng LinkedList để quản lý tập hợp các Doctor).
    """

    def __init__(self, doctor_id: str, name: str, specialty: str,
                 phone: str, email: str = ""):
        self.doctor_id    = doctor_id   # Mã bác sĩ (BS001, BS002, …)
        self.name         = name
        self.specialty    = specialty   # Chuyên khoa
        self.phone        = phone
        self.email        = email
        self.working_slots = []         # list[WorkingSlot] – nội bộ object

    # ------------------------------------------------------------------ #
    def get_slots_for_day(self, day_of_week: int):
        """Trả về danh sách WorkingSlot trong ngày day_of_week"""
        result = []
        for ws in self.working_slots:
            if ws.day_of_week == day_of_week:
                result.append(ws)
        return result

    def add_working_slot(self, working_slot: WorkingSlot):
        self.working_slots.append(working_slot)

    # ------------------------------------------------------------------ #
    def to_dict(self):
        return {
            "doctor_id":    self.doctor_id,
            "name":         self.name,
            "specialty":    self.specialty,
            "phone":        self.phone,
            "email":        self.email,
            "working_slots": [ws.to_dict() for ws in self.working_slots]
        }

    @staticmethod
    def from_dict(d):
        doc = Doctor(
            d["doctor_id"], d["name"], d["specialty"],
            d["phone"],     d.get("email", "")
        )
        for ws_data in d.get("working_slots", []):
            doc.working_slots.append(WorkingSlot.from_dict(ws_data))
        return doc

    def __str__(self):
        return (f"[{self.doctor_id}] BS. {self.name} "
                f"| Chuyên khoa: {self.specialty} "
                f"| SĐT: {self.phone}")
