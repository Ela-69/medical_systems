"""
models/appointment.py – Model Cuộc hẹn khám
"""
from config import (STATUS_PENDING, STATUS_CONFIRMED,
                    STATUS_CANCELLED, STATUS_COMPLETED)


class Appointment:
    """
    Cuộc hẹn khám bệnh.
    Mỗi cuộc hẹn xác định duy nhất bởi (doctor_id, date, time_slot).
    """

    def __init__(self, appointment_id: str, patient_id: str, doctor_id: str,
                 date: str, time_slot: str, symptoms: str = "",
                 status: str = STATUS_PENDING):
        self.appointment_id = appointment_id   # APT001, APT002, …
        self.patient_id     = patient_id
        self.doctor_id      = doctor_id
        self.date           = date             # "DD/MM/YYYY"
        self.time_slot      = time_slot        # "HH:MM"
        self.symptoms       = symptoms         # Triệu chứng ban đầu (bệnh nhân tự ghi)
        self.status         = status

    # ------------------------------------------------------------------ #
    def is_active(self):
        """Cuộc hẹn còn hiệu lực (chưa huỷ, chưa hoàn thành)"""
        return self.status in (STATUS_PENDING, STATUS_CONFIRMED)

    def cancel(self):
        self.status = STATUS_CANCELLED

    def confirm(self):
        self.status = STATUS_CONFIRMED

    def complete(self):
        self.status = STATUS_COMPLETED

    # ------------------------------------------------------------------ #
    def to_dict(self):
        return {
            "appointment_id": self.appointment_id,
            "patient_id":     self.patient_id,
            "doctor_id":      self.doctor_id,
            "date":           self.date,
            "time_slot":      self.time_slot,
            "symptoms":       self.symptoms,
            "status":         self.status
        }

    @staticmethod
    def from_dict(d):
        return Appointment(
            d["appointment_id"], d["patient_id"],  d["doctor_id"],
            d["date"],           d["time_slot"],   d.get("symptoms", ""),
            d.get("status", STATUS_PENDING)
        )

    def __str__(self):
        status_vn = {
            STATUS_PENDING:   "Chờ xác nhận",
            STATUS_CONFIRMED: "Đã xác nhận",
            STATUS_CANCELLED: "Đã huỷ",
            STATUS_COMPLETED: "Đã khám"
        }
        return (f"[{self.appointment_id}] "
                f"BN: {self.patient_id} | BS: {self.doctor_id} | "
                f"{self.date} {self.time_slot} | "
                f"Trạng thái: {status_vn.get(self.status, self.status)}")
