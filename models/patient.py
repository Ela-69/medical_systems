"""
models/patient.py – Model Bệnh nhân
"""


class Patient:
    """Thông tin bệnh nhân"""

    def __init__(self, patient_id: str, name: str, dob: str,
                 phone: str, gender: str, address: str = ""):
        self.patient_id = patient_id   # Mã bệnh nhân (BN001, BN002, …)
        self.name       = name
        self.dob        = dob          # Ngày sinh "DD/MM/YYYY"
        self.phone      = phone
        self.gender     = gender       # "Nam" / "Nữ" / "Khác"
        self.address    = address

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "name":       self.name,
            "dob":        self.dob,
            "phone":      self.phone,
            "gender":     self.gender,
            "address":    self.address
        }

    @staticmethod
    def from_dict(d):
        return Patient(
            d["patient_id"], d["name"], d["dob"],
            d["phone"],      d["gender"], d.get("address", "")
        )

    def __str__(self):
        return (f"[{self.patient_id}] {self.name} "
                f"| Ngày sinh: {self.dob} "
                f"| {self.gender} "
                f"| SĐT: {self.phone}")
