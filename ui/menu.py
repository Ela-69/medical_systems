"""
ui/menu.py – Hệ thống menu tương tác
"""

import os


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str):
    print("\n" + "═" * 50)
    print(f"  {title}")
    print("═" * 50)


def print_menu(title: str, options: list):
    """
    Hiển thị menu và đọc lựa chọn hợp lệ.
    options: list of (key, label) tuples
    Trả về key người dùng chọn.
    """
    print_header(title)
    for key, label in options:
        print(f"  [{key}] {label}")
    print("─" * 50)
    valid_keys = [str(k) for k, _ in options]
    while True:
        choice = input("  Lựa chọn của bạn: ").strip()
        if choice in valid_keys:
            return choice
        print(f"  ⚠  Vui lòng chọn: {', '.join(valid_keys)}")


def input_str(prompt: str, required: bool = True) -> str:
    while True:
        val = input(f"  {prompt}: ").strip()
        if val or not required:
            return val
        print("  ⚠  Không được để trống.")


def input_date(prompt: str) -> str:
    """Nhập ngày định dạng DD/MM/YYYY với kiểm tra cơ bản"""
    while True:
        val = input(f"  {prompt} (DD/MM/YYYY): ").strip()
        parts = val.split("/")
        if (len(parts) == 3 and parts[0].isdigit()
                and parts[1].isdigit() and parts[2].isdigit()
                and 1 <= int(parts[0]) <= 31
                and 1 <= int(parts[1]) <= 12
                and 2000 <= int(parts[2]) <= 2100):
            return val
        print("  ⚠  Định dạng sai. Ví dụ: 25/12/2025")


def input_time(prompt: str) -> str:
    """Nhập giờ định dạng HH:MM"""
    while True:
        val = input(f"  {prompt} (HH:MM): ").strip()
        parts = val.split(":")
        if (len(parts) == 2 and parts[0].isdigit()
                and parts[1].isdigit()
                and 0 <= int(parts[0]) <= 23
                and 0 <= int(parts[1]) <= 59):
            return val
        print("  ⚠  Định dạng sai. Ví dụ: 08:30")


def input_int(prompt: str, min_val: int = 0, max_val: int = 999) -> int:
    while True:
        val = input(f"  {prompt} ({min_val}–{max_val}): ").strip()
        if val.isdigit():
            n = int(val)
            if min_val <= n <= max_val:
                return n
        print(f"  ⚠  Nhập số nguyên từ {min_val} đến {max_val}.")


def confirm(prompt: str = "Xác nhận?") -> bool:
    ans = input(f"  {prompt} (y/n): ").strip().lower()
    return ans in ("y", "yes", "có", "co")


def pause():
    input("\n  Nhấn Enter để tiếp tục...")


# ====================================================================== #
#  CÁC MENU CON                                                          #
# ====================================================================== #

class DoctorMenu:
    def __init__(self, doctor_service):
        self.svc = doctor_service

    def run(self):
        while True:
            choice = print_menu("QUẢN LÝ BÁC SĨ", [
                ("1", "Xem danh sách bác sĩ"),
                ("2", "Xem chi tiết bác sĩ"),
                ("3", "Thêm bác sĩ"),
                ("4", "Cập nhật thông tin bác sĩ"),
                ("5", "Thêm khung giờ làm việc"),
                ("6", "Xoá bác sĩ"),
                ("7", "Tìm kiếm bác sĩ"),
                ("0", "← Quay lại"),
            ])
            if choice == "0":
                break
            elif choice == "1":
                self._list_doctors()
            elif choice == "2":
                self._view_doctor()
            elif choice == "3":
                self._add_doctor()
            elif choice == "4":
                self._update_doctor()
            elif choice == "5":
                self._add_working_slot()
            elif choice == "6":
                self._delete_doctor()
            elif choice == "7":
                self._search_doctor()

    def _list_doctors(self):
        print_header("DANH SÁCH BÁC SĨ")
        self.svc.print_all()
        pause()

    def _view_doctor(self):
        doc_id = input_str("Nhập mã bác sĩ")
        self.svc.print_detail(doc_id)
        pause()

    def _add_doctor(self):
        print_header("THÊM BÁC SĨ MỚI")
        name      = input_str("Họ và tên")
        specialty = input_str("Chuyên khoa")
        phone     = input_str("Số điện thoại")
        email     = input_str("Email", required=False)
        doc = self.svc.add_doctor(name, specialty, phone, email)
        print(f"\n  ✓ Đã thêm: {doc}")
        pause()

    def _update_doctor(self):
        doc_id = input_str("Nhập mã bác sĩ cần cập nhật")
        doc = self.svc.get_doctor_by_id(doc_id)
        if doc is None:
            print("  Không tìm thấy bác sĩ.")
            pause()
            return
        print(f"  Để trống nếu không thay đổi.")
        name      = input_str("Họ và tên mới", required=False) or doc.name
        specialty = input_str("Chuyên khoa mới", required=False) or doc.specialty
        phone     = input_str("SĐT mới", required=False) or doc.phone
        self.svc.update_doctor(doc_id, name=name, specialty=specialty, phone=phone)
        print("  ✓ Đã cập nhật.")
        pause()

    def _add_working_slot(self):
        print_header("THÊM KHUNG GIỜ LÀM VIỆC")
        doc_id = input_str("Mã bác sĩ")
        from config import DAY_NAMES
        for k, v in DAY_NAMES.items():
            print(f"    {k}: {v}")
        day    = input_int("Chọn thứ", 0, 6)
        start  = input_time("Giờ bắt đầu")
        end    = input_time("Giờ kết thúc")
        ok = self.svc.add_working_slot(doc_id, day, start, end)
        print("  ✓ Đã thêm." if ok else "  ✗ Không tìm thấy bác sĩ.")
        pause()

    def _delete_doctor(self):
        doc_id = input_str("Mã bác sĩ cần xoá")
        if confirm(f"Xoá bác sĩ {doc_id}?"):
            ok = self.svc.delete_doctor(doc_id)
            print("  ✓ Đã xoá." if ok else "  ✗ Không tìm thấy.")
        pause()

    def _search_doctor(self):
        kw = input_str("Nhập từ khoá tìm kiếm")
        results = self.svc.search_by_name(kw)
        if not results:
            print("  Không tìm thấy kết quả.")
        for doc in results:
            print(f"  {doc}")
        pause()


# ------------------------------------------------------------------ #

class PatientMenu:
    def __init__(self, patient_service):
        self.svc = patient_service

    def run(self):
        while True:
            choice = print_menu("QUẢN LÝ BỆNH NHÂN", [
                ("1", "Xem danh sách bệnh nhân"),
                ("2", "Xem chi tiết bệnh nhân"),
                ("3", "Thêm bệnh nhân"),
                ("4", "Cập nhật thông tin"),
                ("5", "Tìm kiếm"),
                ("6", "Xoá bệnh nhân"),
                ("0", "← Quay lại"),
            ])
            if choice == "0":
                break
            elif choice == "1":
                print_header("DANH SÁCH BỆNH NHÂN")
                self.svc.print_all()
                pause()
            elif choice == "2":
                pat_id = input_str("Nhập mã bệnh nhân")
                self.svc.print_detail(pat_id)
                pause()
            elif choice == "3":
                self._add_patient()
            elif choice == "4":
                self._update_patient()
            elif choice == "5":
                kw = input_str("Từ khoá tìm kiếm")
                results = self.svc.search_by_name(kw)
                for p in results:
                    print(f"  {p}")
                if not results:
                    print("  Không tìm thấy.")
                pause()
            elif choice == "6":
                pat_id = input_str("Mã bệnh nhân cần xoá")
                if confirm(f"Xoá bệnh nhân {pat_id}?"):
                    ok = self.svc.delete_patient(pat_id)
                    print("  ✓ Đã xoá." if ok else "  ✗ Không tìm thấy.")
                pause()

    def _add_patient(self):
        print_header("THÊM BỆNH NHÂN MỚI")
        name    = input_str("Họ và tên")
        dob     = input_date("Ngày sinh")
        phone   = input_str("Số điện thoại")
        gender  = print_menu("Giới tính", [("1", "Nam"), ("2", "Nữ"), ("3", "Khác")])
        gender  = {"1": "Nam", "2": "Nữ", "3": "Khác"}[gender]
        address = input_str("Địa chỉ", required=False)
        p = self.svc.add_patient(name, dob, phone, gender, address)
        print(f"\n  ✓ Đã thêm: {p}")
        pause()

    def _update_patient(self):
        pat_id = input_str("Mã bệnh nhân")
        p = self.svc.get_patient_by_id(pat_id)
        if p is None:
            print("  Không tìm thấy.")
            pause()
            return
        name  = input_str("Họ tên mới", required=False) or p.name
        phone = input_str("SĐT mới",   required=False) or p.phone
        self.svc.update_patient(pat_id, name=name, phone=phone)
        print("  ✓ Đã cập nhật.")
        pause()


# ------------------------------------------------------------------ #

class AppointmentMenu:
    def __init__(self, appointment_service, doctor_service, patient_service):
        self.svc     = appointment_service
        self.doc_svc = doctor_service
        self.pat_svc = patient_service

    def run(self):
        while True:
            choice = print_menu("QUẢN LÝ LỊCH HẸN", [
                ("1", "Đặt lịch hẹn"),
                ("2", "Xem lịch hẹn theo ngày"),
                ("3", "Xem lịch hẹn của bệnh nhân"),
                ("4", "Xem lịch hẹn của bác sĩ"),
                ("5", "Xác nhận cuộc hẹn"),
                ("6", "Huỷ cuộc hẹn"),
                ("7", "Hoàn tất khám & lập bệnh án"),
                ("8", "Xem bệnh án"),
                ("0", "← Quay lại"),
            ])
            if choice == "0":
                break
            elif choice == "1":
                self._book()
            elif choice == "2":
                date = input_date("Nhập ngày")
                self.svc.print_appointments_by_date(date)
                pause()
            elif choice == "3":
                pat_id = input_str("Mã bệnh nhân")
                apts = self.svc.get_appointments_by_patient(pat_id)
                for a in apts: print(f"  {a}")
                if not apts: print("  Không có cuộc hẹn nào.")
                pause()
            elif choice == "4":
                doc_id = input_str("Mã bác sĩ")
                date   = input_date("Ngày")
                from services.report_service import ReportService
                # hiển thị nhanh
                apts = self.svc.get_appointments_by_doctor(doc_id)
                filtered = [a for a in apts if a.date == date]
                for a in filtered: print(f"  {a}")
                if not filtered: print("  Không có cuộc hẹn.")
                pause()
            elif choice == "5":
                apt_id = input_str("Mã cuộc hẹn")
                ok = self.svc.confirm_appointment(apt_id)
                print("  ✓ Đã xác nhận." if ok else "  ✗ Không tìm thấy.")
                pause()
            elif choice == "6":
                apt_id = input_str("Mã cuộc hẹn")
                if confirm("Huỷ cuộc hẹn này?"):
                    ok = self.svc.cancel_appointment(apt_id)
                    print("  ✓ Đã huỷ." if ok else "  ✗ Không tìm thấy.")
                pause()
            elif choice == "7":
                self._complete()
            elif choice == "8":
                rec_id = input_str("Mã bệnh án (REC...)")
                self.svc.print_record_detail(rec_id)
                pause()

    def _book(self):
        print_header("ĐẶT LỊCH HẸN")
        # Chọn bác sĩ theo chuyên khoa
        specialty = input_str("Chuyên khoa cần khám (hoặc Enter để xem tất cả)",
                              required=False)
        if specialty:
            doctors = self.doc_svc.get_by_specialty(specialty)
        else:
            doctors = self.doc_svc.get_all_doctors().to_python_list()
        if not doctors:
            print("  Không tìm thấy bác sĩ phù hợp.")
            pause()
            return
        print("\n  Danh sách bác sĩ:")
        for d in doctors:
            print(f"    {d}")

        doc_id = input_str("Nhập mã bác sĩ")
        date   = input_date("Ngày khám")

        free_slots = self.svc.get_available_slots(doc_id, date)
        if not free_slots:
            print(f"  Không còn khung giờ trống vào ngày {date}.")
            pause()
            return
        print("\n  Khung giờ còn trống:")
        for i, s in enumerate(free_slots):
            print(f"    [{i+1}] {s}")

        idx = input_int("Chọn số thứ tự khung giờ", 1, len(free_slots)) - 1
        time_slot = free_slots[idx]

        pat_id   = input_str("Mã bệnh nhân")
        symptoms = input_str("Triệu chứng ban đầu", required=False)

        ok, result = self.svc.book_appointment(
            pat_id, doc_id, date, time_slot, symptoms)
        if ok:
            print(f"\n  ✓ Đặt lịch thành công!\n  {result}")
        else:
            print(f"\n  ✗ Thất bại: {result}")
        pause()

    def _complete(self):
        print_header("HOÀN TẤT KHÁM & LẬP BỆNH ÁN")
        apt_id      = input_str("Mã cuộc hẹn")
        diagnosis   = input_str("Chẩn đoán / kết luận")
        notes       = input_str("Ghi chú", required=False)
        prescription = input_str("Đơn thuốc", required=False)
        ok, result  = self.svc.complete_appointment(
            apt_id, diagnosis, notes, prescription)
        if ok:
            print(f"\n  ✓ Đã lập bệnh án: {result.record_id}")
        else:
            print(f"  ✗ Lỗi: {result}")
        pause()


# ------------------------------------------------------------------ #

class ReportMenu:
    def __init__(self, report_service):
        self.svc = report_service

    def run(self):
        while True:
            choice = print_menu("BÁO CÁO & THỐNG KÊ", [
                ("1", "Tổng quan hệ thống"),
                ("2", "Báo cáo cuộc hẹn trong ngày"),
                ("3", "Bác sĩ được đặt nhiều nhất"),
                ("4", "Lịch sử khám của bệnh nhân"),
                ("5", "Lịch làm việc của bác sĩ trong ngày"),
                ("0", "← Quay lại"),
            ])
            if choice == "0":
                break
            elif choice == "1":
                self.svc.report_summary()
                pause()
            elif choice == "2":
                date = input_date("Ngày")
                self.svc.report_daily(date)
                pause()
            elif choice == "3":
                top = input_int("Số bác sĩ muốn xem", 1, 20)
                self.svc.report_most_booked_doctors(top)
                pause()
            elif choice == "4":
                pat_id = input_str("Mã bệnh nhân")
                self.svc.report_visit_count_by_patient(pat_id)
                pause()
            elif choice == "5":
                doc_id = input_str("Mã bác sĩ")
                date   = input_date("Ngày")
                self.svc.report_doctor_schedule(doc_id, date)
                pause()
