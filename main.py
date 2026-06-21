"""
main.py – Điểm khởi động hệ thống Quản lý Lịch Khám
"""

from services.doctor_service      import DoctorService
from services.patient_service     import PatientService
from services.appointment_service import AppointmentService
from services.report_service      import ReportService
from ui.menu import (print_menu, print_header,
                     DoctorMenu, PatientMenu, AppointmentMenu, ReportMenu)


def main():
    print_header("HỆ THỐNG QUẢN LÝ LỊCH KHÁM")

    # Khởi tạo service layer
    doc_svc = DoctorService()
    pat_svc = PatientService()
    apt_svc = AppointmentService(doc_svc, pat_svc)
    rpt_svc = ReportService(doc_svc, pat_svc, apt_svc)

    # Khởi tạo menu
    doc_menu = DoctorMenu(doc_svc)
    pat_menu = PatientMenu(pat_svc)
    apt_menu = AppointmentMenu(apt_svc, doc_svc, pat_svc)
    rpt_menu = ReportMenu(rpt_svc)

    # Vòng lặp menu chính
    while True:
        choice = print_menu("MENU CHÍNH – QUẢN LÝ LỊCH KHÁM", [
            ("1", "Quản lý Bác sĩ"),
            ("2", "Quản lý Bệnh nhân"),
            ("3", "Đặt / Quản lý Lịch hẹn"),
            ("4", "Báo cáo & Thống kê"),
            ("0", "Thoát chương trình"),
        ])

        if choice == "0":
            print("\n  Cảm ơn đã sử dụng hệ thống. Tạm biệt!\n")
            break
        elif choice == "1":
            doc_menu.run()
        elif choice == "2":
            pat_menu.run()
        elif choice == "3":
            apt_menu.run()
        elif choice == "4":
            rpt_menu.run()


if __name__ == "__main__":
    main()
