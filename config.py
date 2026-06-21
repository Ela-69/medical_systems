"""
config.py - Cấu hình hệ thống quản lý lịch khám
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, "data")

# Đường dẫn file JSON
DOCTORS_FILE         = os.path.join(DATA_DIR, "doctors.json")
PATIENTS_FILE        = os.path.join(DATA_DIR, "patients.json")
APPOINTMENTS_FILE    = os.path.join(DATA_DIR, "appointments.json")
MEDICAL_RECORDS_FILE = os.path.join(DATA_DIR, "medical_records.json")

# Cài đặt lịch khám
SLOT_DURATION_MINUTES = 30   # Mỗi khung giờ 30 phút

# Trạng thái cuộc hẹn
STATUS_PENDING   = "pending"       # Chờ xác nhận
STATUS_CONFIRMED = "confirmed"     # Đã xác nhận
STATUS_CANCELLED = "cancelled"     # Đã huỷ
STATUS_COMPLETED = "completed"     # Đã khám xong

# Ngày trong tuần
DAY_NAMES = {
    0: "Thứ Hai",
    1: "Thứ Ba",
    2: "Thứ Tư",
    3: "Thứ Năm",
    4: "Thứ Sáu",
    5: "Thứ Bảy",
    6: "Chủ Nhật"
}
