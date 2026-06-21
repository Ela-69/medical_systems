"""
services/patient_service.py – Nghiệp vụ quản lý Bệnh nhân
"""

from config import PATIENTS_FILE
from models.patient import Patient
from storage.json_handler import JsonHandler
from data_structures.linked_list import LinkedList
from data_structures.algorithms import bubble_sort, linear_search_contains


class PatientService:

    def __init__(self):
        self._handler  = JsonHandler(PATIENTS_FILE, Patient)
        self._patients: LinkedList = self._handler.load()

    # ------------------------------------------------------------------ #
    #  CRUD                                                              #
    # ------------------------------------------------------------------ #
    def add_patient(self, name: str, dob: str, phone: str,
                    gender: str, address: str = "") -> Patient:
        new_id = self._handler.generate_id(self._patients, "BN", "patient_id")
        p      = Patient(new_id, name, dob, phone, gender, address)
        self._patients.append(p)
        self._save()
        return p

    def get_all_patients(self) -> LinkedList:
        return self._patients

    def get_patient_by_id(self, patient_id: str):
        return self._patients.find_by_attr("patient_id", patient_id)

    def update_patient(self, patient_id: str, **kwargs) -> bool:
        p = self.get_patient_by_id(patient_id)
        if p is None:
            return False
        for key, val in kwargs.items():
            if hasattr(p, key):
                setattr(p, key, val)
        self._save()
        return True

    def delete_patient(self, patient_id: str) -> bool:
        removed = self._patients.remove_by_attr("patient_id", patient_id)
        if removed:
            self._save()
        return removed

    def search_by_name(self, keyword: str) -> list:
        return linear_search_contains(self._patients, "name", keyword)

    def search_by_phone(self, phone: str):
        return self._patients.find_by_attr("phone", phone)

    # ------------------------------------------------------------------ #
    #  Hiển thị                                                          #
    # ------------------------------------------------------------------ #
    def print_all(self):
        if self._patients.is_empty():
            print("  (Chưa có bệnh nhân nào)")
            return
        bubble_sort(self._patients, "name")
        for p in self._patients:
            print(f"  {p}")

    def print_detail(self, patient_id: str):
        p = self.get_patient_by_id(patient_id)
        if p is None:
            print("  Không tìm thấy bệnh nhân.")
            return
        print(f"\n  ── Thông tin bệnh nhân ──")
        print(f"  Mã BN   : {p.patient_id}")
        print(f"  Họ tên  : {p.name}")
        print(f"  Ngày sinh: {p.dob}")
        print(f"  Giới tính: {p.gender}")
        print(f"  SĐT     : {p.phone}")
        print(f"  Địa chỉ : {p.address or '(chưa có)'}")

    # ------------------------------------------------------------------ #
    def _save(self):
        self._handler.save(self._patients)
