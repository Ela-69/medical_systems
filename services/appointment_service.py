"""
services/appointment_service.py – Nghiệp vụ đặt / quản lý lịch hẹn
Logic:
  • Kiểm tra trùng lịch (doctor + date + time_slot)
  • Kiểm tra slot thuộc khung giờ làm việc của bác sĩ
  • Sinh danh sách slot trống để bệnh nhân chọn
"""

from config import (APPOINTMENTS_FILE, MEDICAL_RECORDS_FILE,
                    STATUS_PENDING, STATUS_CONFIRMED,
                    STATUS_CANCELLED, STATUS_COMPLETED)
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from storage.json_handler import JsonHandler
from data_structures.linked_list import LinkedList
from data_structures.algorithms import bubble_sort, linear_search_all


class AppointmentService:

    def __init__(self, doctor_service, patient_service):
        self._doctor_svc  = doctor_service
        self._patient_svc = patient_service
        self._apt_handler = JsonHandler(APPOINTMENTS_FILE, Appointment)
        self._rec_handler = JsonHandler(MEDICAL_RECORDS_FILE, MedicalRecord)
        self._appointments: LinkedList = self._apt_handler.load()
        self._records:      LinkedList = self._rec_handler.load()

    # ================================================================== #
    #  ĐẶT LỊCH                                                          #
    # ================================================================== #
    def get_available_slots(self, doctor_id: str, date: str) -> list:
        """Trả về list khung giờ còn trống của bác sĩ trong ngày date"""
        booked = self._get_booked_slots(doctor_id, date)
        return self._doctor_svc.generate_time_slots(doctor_id, date, booked)

    def book_appointment(self, patient_id: str, doctor_id: str,
                         date: str, time_slot: str,
                         symptoms: str = "") -> tuple:
        """
        Đặt lịch hẹn.
        Trả về (True, Appointment) nếu thành công,
                (False, reason_str)  nếu thất bại.
        """
        # 1. Kiểm tra bệnh nhân & bác sĩ tồn tại
        if self._patient_svc.get_patient_by_id(patient_id) is None:
            return False, "Không tìm thấy bệnh nhân."
        if self._doctor_svc.get_doctor_by_id(doctor_id) is None:
            return False, "Không tìm thấy bác sĩ."

        # 2. Kiểm tra slot có nằm trong lịch làm việc không
        available = self.get_available_slots(doctor_id, date)
        slot_valid = False
        for s in available:
            if s == time_slot:
                slot_valid = True
                break
        if not slot_valid:
            return False, f"Khung giờ {time_slot} ngày {date} không hợp lệ hoặc đã bị đặt."

        # 3. Kiểm tra bệnh nhân chưa có lịch trùng với bác sĩ khác cùng slot
        if self._patient_has_appointment(patient_id, date, time_slot):
            return False, f"Bệnh nhân đã có lịch hẹn vào {date} lúc {time_slot}."

        # 4. Tạo cuộc hẹn
        new_id = self._apt_handler.generate_id(
            self._appointments, "APT", "appointment_id")
        apt = Appointment(new_id, patient_id, doctor_id,
                          date, time_slot, symptoms, STATUS_PENDING)
        self._appointments.append(apt)
        self._apt_handler.save(self._appointments)
        return True, apt

    # ================================================================== #
    #  CẬP NHẬT TRẠNG THÁI                                               #
    # ================================================================== #
    def confirm_appointment(self, appointment_id: str) -> bool:
        apt = self._appointments.find_by_attr("appointment_id", appointment_id)
        if apt is None:
            return False
        apt.confirm()
        self._apt_handler.save(self._appointments)
        return True

    def cancel_appointment(self, appointment_id: str) -> bool:
        apt = self._appointments.find_by_attr("appointment_id", appointment_id)
        if apt is None:
            return False
        apt.cancel()
        self._apt_handler.save(self._appointments)
        return True

    # ================================================================== #
    #  HOÀN TẤT KHÁM – TẠO BỆNH ÁN                                       #
    # ================================================================== #
    def complete_appointment(self, appointment_id: str,
                              diagnosis: str, notes: str = "",
                              prescription: str = "") -> tuple:
        """
        Hoàn tất lần khám: đánh dấu completed & tạo bệnh án.
        Trả về (True, MedicalRecord) hoặc (False, reason).
        """
        apt = self._appointments.find_by_attr("appointment_id", appointment_id)
        if apt is None:
            return False, "Không tìm thấy cuộc hẹn."
        if apt.status == STATUS_COMPLETED:
            return False, "Cuộc hẹn đã được hoàn tất trước đó."
        if apt.status == STATUS_CANCELLED:
            return False, "Cuộc hẹn đã bị huỷ."

        apt.complete()
        self._apt_handler.save(self._appointments)

        # Tạo bệnh án
        rec_id = self._rec_handler.generate_id(
            self._records, "REC", "record_id")
        rec = MedicalRecord(
            rec_id, apt.appointment_id, apt.patient_id, apt.doctor_id,
            apt.date, apt.symptoms, diagnosis, notes, prescription
        )
        self._records.append(rec)
        self._rec_handler.save(self._records)
        return True, rec

    # ================================================================== #
    #  TRUY VẤN                                                          #
    # ================================================================== #
    def get_appointments_by_date(self, date: str) -> list:
        return linear_search_all(self._appointments, "date", date)

    def get_appointments_by_doctor(self, doctor_id: str) -> list:
        return linear_search_all(self._appointments, "doctor_id", doctor_id)

    def get_appointments_by_patient(self, patient_id: str) -> list:
        return linear_search_all(self._appointments, "patient_id", patient_id)

    def get_records_by_patient(self, patient_id: str) -> list:
        return linear_search_all(self._records, "patient_id", patient_id)

    def get_all_appointments(self) -> LinkedList:
        return self._appointments

    def get_all_records(self) -> LinkedList:
        return self._records

    # ================================================================== #
    #  HIỂN THỊ                                                          #
    # ================================================================== #
    def print_appointments_by_date(self, date: str):
        apts = self.get_appointments_by_date(date)
        if not apts:
            print(f"  Không có cuộc hẹn nào vào ngày {date}.")
            return
        print(f"\n  ── Danh sách cuộc hẹn ngày {date} ({len(apts)} cuộc) ──")
        # Sắp xếp theo time_slot (bubble sort trên list tạm)
        n = len(apts)
        for i in range(n - 1):
            for j in range(n - 1 - i):
                if apts[j].time_slot > apts[j + 1].time_slot:
                    apts[j], apts[j + 1] = apts[j + 1], apts[j]
        for apt in apts:
            print(f"  {apt}")

    def print_record_detail(self, record_id: str):
        rec = self._records.find_by_attr("record_id", record_id)
        if rec is None:
            print("  Không tìm thấy bệnh án.")
            return
        print(f"\n  ── Bệnh án {rec.record_id} ──")
        print(f"  Bệnh nhân : {rec.patient_id}")
        print(f"  Bác sĩ    : {rec.doctor_id}")
        print(f"  Ngày khám : {rec.date}")
        print(f"  Triệu chứng: {rec.symptoms or '(không ghi)'}")
        print(f"  Chẩn đoán : {rec.diagnosis or '(chưa có)'}")
        print(f"  Ghi chú   : {rec.notes or '(không có)'}")
        print(f"  Đơn thuốc : {rec.prescription or '(không có)'}")

    # ================================================================== #
    #  NỘI BỘ                                                            #
    # ================================================================== #
    def _get_booked_slots(self, doctor_id: str, date: str) -> list:
        """Trả về list khung giờ đã đặt (còn hiệu lực) của bác sĩ trong ngày"""
        booked = []
        for apt in self._appointments:
            if (apt.doctor_id == doctor_id and apt.date == date
                    and apt.is_active()):
                booked.append(apt.time_slot)
        return booked

    def _patient_has_appointment(self, patient_id: str,
                                  date: str, time_slot: str) -> bool:
        """Kiểm tra bệnh nhân đã có lịch hẹn vào đúng ngày + giờ chưa"""
        for apt in self._appointments:
            if (apt.patient_id == patient_id and apt.date == date
                    and apt.time_slot == time_slot and apt.is_active()):
                return True
        return False
