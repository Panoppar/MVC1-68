from model import Model
from view import View, AdminDashboardFrame, StudentProfileFrame, RegistrationFrame, LoginFrame, GradeEntryFrame, AdminStudentProfileFrame
from datetime import datetime

class Controller:
    def __init__(self):
        self.model = Model()
        self.view = View(self)
        self.current_user = None
        self.current_subject_id = None

    def run(self):
        self.view.mainloop()

    def login(self, username):
        if username == '69999999':
            self.current_user = 'admin'
            self.view.show_message("เข้าสู่ระบบสำเร็จ", "เข้าสู่ระบบในฐานะแอดมิน")
            self.show_admin_dashboard()
        else:
            try:
                student_id = int(username)
                student = self.model.get_student_by_id(student_id)
                # Business Rule: ตรวจสอบอายุ >= 15 ปี
                today = datetime.now()
                birth_date = datetime.strptime(student['birth_date'], '%Y-%m-%d')
                age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                if age < 15:
                    self.view.show_message("เข้าสู่ระบบล้มเหลว", "อายุต้องไม่ต่ำกว่า 15 ปี")
                    return
                
                self.current_user = student_id
                self.view.show_message("เข้าสู่ระบบสำเร็จ", f"เข้าสู่ระบบในฐานะนักเรียน {student['first_name']}")
                self.show_student_profile()
            except (ValueError, IndexError):
                self.view.show_message("เข้าสู่ระบบล้มเหลว", "ไม่พบรหัสผู้ใช้งานนี้")

    def logout(self):
        """จัดการการออกจากระบบ"""
        self.current_user = None  # ล้างสถานะผู้ใช้งาน
        self.current_subject_id = None # ล้างสถานะวิชาที่กำลังทำงาน
        self.view.show_message("สำเร็จ", "ออกจากระบบเรียบร้อยแล้ว")
        self.view.switch_frame(LoginFrame) # กลับไปที่หน้าล็อกอิน

    def show_admin_dashboard(self):
        """แสดงหน้า Admin Dashboard"""
        if self.current_user == 'admin':
            all_students = self.model.get_all_students()
            self.view.switch_frame(AdminDashboardFrame, students_df=all_students)
        else:
            self.view.show_message("ข้อผิดพลาด", "คุณไม่มีสิทธิ์เข้าถึงหน้านี้")

    def show_admin_student_profile(self, student_id):
        """Display a student's profile for the admin."""
        # Get data from the Model
        student_info = self.model.get_student_by_id(student_id)
        registered_subjects = self.model.get_registered_subjects_by_student_id(student_id)
        # Tell the View to switch to the new frame with the data
        self.view.switch_frame(AdminStudentProfileFrame, student_info=student_info, registered_subjects=registered_subjects)

    def show_grade_entry_page(self, subject_id):
        try:
            subject_info = self.model.subjects[self.model.subjects['subject_id'] == subject_id].iloc[0]
            registered_students = self.model.get_students_for_subject(subject_id)
            
            self.current_subject_id = subject_id
            self.view.switch_frame(GradeEntryFrame, subject_name=subject_info['subject_name'], registered_students_df=registered_students)
        except IndexError:
            self.view.show_message("ข้อผิดพลาด", "ไม่พบรหัสวิชานี้")

    # อัปเดตเกรดของนักเรียนทีละคน
    def update_grade_single_student(self, student_id, grade):
        subject_id = self.current_subject_id
        if subject_id:
            if self.model.update_grade(student_id, subject_id, grade):
                self.view.show_message("สำเร็จ", f"บันทึกเกรดของนักเรียน {student_id} เรียบร้อยแล้ว")
                # รีเฟรชหน้าจอหลังจากอัปเดต
                self.show_grade_entry_page(subject_id)
            else:
                self.view.show_message("ข้อผิดพลาด", "ไม่สามารถบันทึกเกรดได้")
        else:
            self.view.show_message("ข้อผิดพลาด", "ไม่พบข้อมูลวิชาที่กำลังทำงาน")

    def show_student_profile(self):
        student_info = self.model.get_student_by_id(self.current_user)
        registered_subjects = self.model.get_registered_subjects_by_student_id(self.current_user)
        self.view.switch_frame(StudentProfileFrame, student_info=student_info, registered_subjects=registered_subjects)

    def show_registration_page(self):
        available_subjects = self.model.get_available_subjects_for_student(self.current_user)
        self.view.switch_frame(RegistrationFrame, available_subjects=available_subjects)
    
    def register_subject(self, subject_id):
        success, message = self.model.register_subject(self.current_user, int(subject_id))
        self.view.show_message("ผลการลงทะเบียน", message)
        if success:
            self.show_student_profile()
            