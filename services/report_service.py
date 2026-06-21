"""
services/report_service.py – Báo cáo & thống kê
Tất cả đếm/xếp hạng đều dùng thuật toán tự cài đặt.
"""

from data_structures.algorithms import count_occurrences, bubble_sort
from data_structures.linked_list import LinkedList


class ReportService:

    def __init__(self, doctor_service, patient_service, appointment_service):
        self._doc_svc = doctor_service
        self._pat_svc = patient_service
        self._apt_svc = appointment_service

    # ------------------------------------------------------------------ #
    #  BÁO CÁO NGÀY                                                      #
    # ------------------------------------------------------------------ #
    def report_daily(self, date: str):
        """Số cuộc hẹn trong ngày, phân theo trạng thái"""
        apts = self._apt_svc.get_appointments_by_date(date)
        total     = len(apts)
        pending   = 0
        confirmed = 0
        completed = 0
        cancelled = 0
        for a in apts:
            if a.status == "pending":    pending   += 1
            elif a.status == "confirmed": confirmed += 1
            elif a.status == "completed": completed += 1
            elif a.status == "cancelled": cancelled += 1

        print(f"\n  ══ Báo cáo ngày {date} ══")
        print(f"  Tổng cuộc hẹn  : {total}")
        print(f"    Chờ xác nhận : {pending}")
        print(f"    Đã xác nhận  : {confirmed}")
        print(f"    Đã khám xong : {completed}")
        print(f"    Đã huỷ       : {cancelled}")

        if apts:
            print(f"\n  Chi tiết:")
            for a in apts:
                pat = self._pat_svc.get_patient_by_id(a.patient_id)
                doc = self._doc_svc.get_doctor_by_id(a.doctor_id)
                pat_name = pat.name if pat else a.patient_id
                doc_name = doc.name if doc else a.doctor_id
                print(f"    {a.time_slot}  BN: {pat_name:<20} BS: {doc_name}")

    # ------------------------------------------------------------------ #
    #  BÁC SĨ ĐƯỢC ĐẶT NHIỀU NHẤT                                        #
    # ------------------------------------------------------------------ #
    def report_most_booked_doctors(self, top_n: int = 5):
        """Xếp hạng bác sĩ theo số cuộc hẹn (tự đếm, không dùng Counter)"""
        all_apts = self._apt_svc.get_all_appointments()
        if all_apts.is_empty():
            print("  Chưa có dữ liệu cuộc hẹn.")
            return

        ranking = count_occurrences(all_apts, "doctor_id")

        print(f"\n  ══ Top {top_n} bác sĩ được đặt nhiều nhất ══")
        shown = 0
        for doctor_id, count in ranking:
            if shown >= top_n:
                break
            doc = self._doc_svc.get_doctor_by_id(doctor_id)
            name = doc.name if doc else doctor_id
            spec = doc.specialty if doc else "?"
            print(f"  {shown+1}. BS. {name:<25} ({spec:<20}) – {count} cuộc hẹn")
            shown += 1

    # ------------------------------------------------------------------ #
    #  SỐ LẦN KHÁM THEO BỆNH NHÂN                                        #
    # ------------------------------------------------------------------ #
    def report_visit_count_by_patient(self, patient_id: str):
        """Số lần khám của một bệnh nhân"""
        records = self._apt_svc.get_records_by_patient(patient_id)
        apts    = self._apt_svc.get_appointments_by_patient(patient_id)
        pat     = self._pat_svc.get_patient_by_id(patient_id)

        if pat is None:
            print("  Không tìm thấy bệnh nhân.")
            return

        print(f"\n  ══ Lịch sử khám của {pat.name} ({patient_id}) ══")
        print(f"  Số lần khám đã hoàn tất: {len(records)}")
        print(f"  Tổng cuộc hẹn           : {len(apts)}")

        if records:
            print(f"\n  Lịch sử bệnh án:")
            # Sắp xếp theo ngày (bubble sort trên list tạm)
            n = len(records)
            for i in range(n - 1):
                for j in range(n - 1 - i):
                    if records[j].date > records[j + 1].date:
                        records[j], records[j + 1] = records[j + 1], records[j]
            for rec in records:
                doc = self._doc_svc.get_doctor_by_id(rec.doctor_id)
                doc_name = doc.name if doc else rec.doctor_id
                print(f"    [{rec.record_id}] {rec.date}  "
                      f"BS: {doc_name:<20}  "
                      f"Chẩn đoán: {rec.diagnosis or '(chưa có)'}")

    # ------------------------------------------------------------------ #
    #  THỐNG KÊ TỔNG QUAN                                                #
    # ------------------------------------------------------------------ #
    def report_summary(self):
        """Tổng quan toàn hệ thống"""
        total_docs = len(self._doc_svc.get_all_doctors())
        total_pats = len(self._pat_svc.get_all_patients())
        all_apts   = self._apt_svc.get_all_appointments()
        all_recs   = self._apt_svc.get_all_records()

        total_apts = len(all_apts)
        completed  = 0
        cancelled  = 0
        for a in all_apts:
            if a.status == "completed": completed += 1
            if a.status == "cancelled": cancelled += 1

        print("\n  ══════════════════════════════════")
        print("       TỔNG QUAN HỆ THỐNG           ")
        print("  ══════════════════════════════════")
        print(f"  Bác sĩ            : {total_docs}")
        print(f"  Bệnh nhân         : {total_pats}")
        print(f"  Tổng cuộc hẹn     : {total_apts}")
        print(f"    Đã hoàn thành   : {completed}")
        print(f"    Đã huỷ          : {cancelled}")
        print(f"  Bệnh án đã lập    : {len(all_recs)}")
        print("  ══════════════════════════════════")

        # Chuyên khoa phổ biến nhất
        if total_apts > 0:
            # Dùng doctor_id → tra chuyên khoa → đếm thủ công
            spec_keys   = []
            spec_counts = []
            for apt in all_apts:
                doc = self._doc_svc.get_doctor_by_id(apt.doctor_id)
                if doc is None:
                    continue
                spec = doc.specialty
                found = False
                for i in range(len(spec_keys)):
                    if spec_keys[i] == spec:
                        spec_counts[i] += 1
                        found = True
                        break
                if not found:
                    spec_keys.append(spec)
                    spec_counts.append(1)

            if spec_keys:
                max_idx = 0
                for i in range(1, len(spec_counts)):
                    if spec_counts[i] > spec_counts[max_idx]:
                        max_idx = i
                print(f"\n  Chuyên khoa được đặt nhiều nhất: "
                      f"{spec_keys[max_idx]} ({spec_counts[max_idx]} lượt)")

    # ------------------------------------------------------------------ #
    #  BÁO CÁO LỊCH BÁC SĨ TRONG NGÀY                                    #
    # ------------------------------------------------------------------ #
    def report_doctor_schedule(self, doctor_id: str, date: str):
        """Hiển thị toàn bộ lịch (đã đặt + trống) của bác sĩ trong ngày"""
        doc = self._doc_svc.get_doctor_by_id(doctor_id)
        if doc is None:
            print("  Không tìm thấy bác sĩ.")
            return

        booked_apts    = []
        booked_slots   = []
        for apt in self._apt_svc.get_all_appointments():
            if apt.doctor_id == doctor_id and apt.date == date and apt.is_active():
                booked_apts.append(apt)
                booked_slots.append(apt.time_slot)

        free_slots = self._doc_svc.generate_time_slots(
            doctor_id, date, booked_slots)

        print(f"\n  ══ Lịch của BS. {doc.name} ngày {date} ══")
        print(f"  Đã đặt: {len(booked_slots)}  |  Còn trống: {len(free_slots)}")

        # Sắp xếp booked_apts theo time_slot
        n = len(booked_apts)
        for i in range(n - 1):
            for j in range(n - 1 - i):
                if booked_apts[j].time_slot > booked_apts[j+1].time_slot:
                    booked_apts[j], booked_apts[j+1] = booked_apts[j+1], booked_apts[j]

        for apt in booked_apts:
            pat = self._pat_svc.get_patient_by_id(apt.patient_id)
            pat_name = pat.name if pat else apt.patient_id
            print(f"    {apt.time_slot}  [ĐÃ ĐẶT]  BN: {pat_name}")
        for s in free_slots:
            print(f"    {s}  [Trống]")
