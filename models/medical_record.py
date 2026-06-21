"""
models/medical_record.py – Model Bệnh án sơ lược
"""


class MedicalRecord:
    """
    Bệnh án sau mỗi lần khám.
    Được tạo khi bác sĩ hoàn tất cuộc hẹn.
    """

    def __init__(self, record_id: str, appointment_id: str,
                 patient_id: str, doctor_id: str,
                 date: str, symptoms: str,
                 diagnosis: str = "", notes: str = "",
                 prescription: str = ""):
        self.record_id      = record_id       # REC001, REC002, …
        self.appointment_id = appointment_id
        self.patient_id     = patient_id
        self.doctor_id      = doctor_id
        self.date           = date            # "DD/MM/YYYY"
        self.symptoms       = symptoms        # Triệu chứng
        self.diagnosis      = diagnosis       # Kết luận / chẩn đoán
        self.notes          = notes           # Ghi chú thêm
        self.prescription   = prescription    # Đơn thuốc (mô tả đơn giản)

    # ------------------------------------------------------------------ #
    def to_dict(self):
        return {
            "record_id":      self.record_id,
            "appointment_id": self.appointment_id,
            "patient_id":     self.patient_id,
            "doctor_id":      self.doctor_id,
            "date":           self.date,
            "symptoms":       self.symptoms,
            "diagnosis":      self.diagnosis,
            "notes":          self.notes,
            "prescription":   self.prescription
        }

    @staticmethod
    def from_dict(d):
        return MedicalRecord(
            d["record_id"],       d["appointment_id"],
            d["patient_id"],      d["doctor_id"],
            d["date"],            d.get("symptoms",     ""),
            d.get("diagnosis",    ""),
            d.get("notes",        ""),
            d.get("prescription", "")
        )

    def __str__(self):
        return (f"[{self.record_id}] "
                f"BN: {self.patient_id} | BS: {self.doctor_id} | "
                f"Ngày: {self.date} | "
                f"Chẩn đoán: {self.diagnosis or '(chưa có)'}")
