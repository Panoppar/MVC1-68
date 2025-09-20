import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import pandas as pd
from datetime import datetime

class View(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("ระบบลงทะเบียนเรียนล่วงหน้า")
        self.geometry("800x600")

        self._frame = None
        self.switch_frame(LoginFrame)

    def switch_frame(self, frame_class, **kwargs):
        """Switches the current frame to a new frame."""
        new_frame = frame_class(self, self.controller, **kwargs)
        if self._frame is not None:
            self._frame.destroy()
        self._frame = new_frame
        self._frame.pack(fill="both", expand=True)

    def show_message(self, title, message):
        messagebox.showinfo(title, message)

# --- Frames for each page ---

class LoginFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        
        tk.Label(self, text="เข้าสู่ระบบ", font=("Helvetica", 16)).pack(pady=20)
        
        tk.Label(self, text="รหัสผู้ใช้งาน:").pack()
        self.username_entry = tk.Entry(self)
        self.username_entry.pack()
        
        tk.Button(self, text="เข้าสู่ระบบ", command=self.login).pack(pady=10)

    def login(self):
        username = self.username_entry.get()
        self.controller.login(username)

class AdminDashboardFrame(tk.Frame):
    def __init__(self, master, controller, students_df):
        super().__init__(master)
        self.controller = controller
        self.students_df = students_df
        
        tk.Label(self, text="หน้าแอดมิน: รายชื่อนักเรียน", font=("Helvetica", 16)).pack(pady=10)
        tk.Button(self, text="ออกจากระบบ", command=self.controller.logout).pack(pady=5, padx=10, anchor='e')
        
        # ส่วนค้นหา
        search_frame = tk.Frame(self)
        search_frame.pack(pady=5)
        tk.Label(search_frame, text="ค้นหานักเรียน(ชื่อ):").pack(side='left', padx=5)
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side='left', padx=5)
        tk.Button(search_frame, text="ค้นหา", command=self.search_students).pack(side='left', padx=5)
        
        # สร้าง Treeview เพื่อแสดงตาราง
        columns = ('รหัสนักเรียน', 'ชื่อ', 'นามสกุล', 'โรงเรียน')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col, command=lambda _col=col: self.sort_column(self.tree, _col, False))
            self.tree.column(col, anchor='center', width=120)

        # จัดการ Double-click event เพื่อดูประวัติ
        self.tree.bind("<Double-1>", self.on_double_click)
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.populate_treeview(self.students_df)

        # ส่วนสำหรับกรอกรหัสวิชาเพื่อกรอกเกรด
        input_frame = tk.Frame(self)
        input_frame.pack(pady=10)
        tk.Label(input_frame, text="ป้อนรหัสวิชาที่ต้องการกรอกเกรด:").pack(side='left', padx=5)
        self.subject_id_entry = tk.Entry(input_frame)
        self.subject_id_entry.pack(side='left', padx=5)
        tk.Button(input_frame, text="ไปยังหน้ากรอกเกรด", command=self.go_to_grade_entry).pack(side='left', padx=5)

    def populate_treeview(self, df):
        """Populate the Treeview with data from a DataFrame."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for index, row in df.iterrows():
            self.tree.insert('', tk.END, values=(row['student_id'], row['first_name'], row['last_name'], row['current_school']))

    def sort_column(self, tree, col, reverse):
        """Sort the Treeview column by the given column."""
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        l.sort(reverse=reverse)
        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)
        tree.heading(col, command=lambda: self.sort_column(tree, col, not reverse))

    def search_students(self):
        query = self.search_entry.get().lower()
        if query:
            filtered_df = self.students_df[
                self.students_df['first_name'].str.lower().str.contains(query) |
                self.students_df['last_name'].str.lower().str.contains(query)
            ]
            self.populate_treeview(filtered_df)
        else:
            self.populate_treeview(self.students_df)

    def on_double_click(self, event):
        """Handle double-click event to show student profile."""
        selected_item = self.tree.focus()
        if selected_item:
            student_id = self.tree.item(selected_item, 'values')[0]
            self.controller.show_admin_student_profile(int(student_id))

    def go_to_grade_entry(self):
        subject_id = self.subject_id_entry.get()
        if subject_id:
            try:
                self.controller.show_grade_entry_page(int(subject_id))
            except ValueError:
                self.controller.view.show_message("ข้อผิดพลาด", "กรุณาป้อนรหัสวิชาเป็นตัวเลข")

class AdminStudentProfileFrame(tk.Frame):
    def __init__(self, master, controller, student_info, registered_subjects):
        super().__init__(master)
        self.controller = controller
        
        tk.Button(self, text="กลับ", command=self.controller.show_admin_dashboard).pack(anchor='w', padx=10, pady=5)
        tk.Label(self, text="ประวัตินักเรียน", font=("Helvetica", 16)).pack(pady=10)
        
        # แสดงข้อมูลนักเรียน
        if not student_info.empty:
            birth_date = datetime.strptime(student_info['birth_date'], '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            
            tk.Label(self, text=f"รหัสนักเรียน: {student_info['student_id']}").pack(anchor='w', padx=10)
            tk.Label(self, text=f"ชื่อ-นามสกุล: {student_info['first_name']} {student_info['last_name']}").pack(anchor='w', padx=10)
            tk.Label(self, text=f"โรงเรียน: {student_info['current_school']}").pack(anchor='w', padx=10)
            tk.Label(self, text=f"วันเกิด: {student_info['birth_date']}").pack(anchor='w', padx=10)
            tk.Label(self, text=f"อายุ: {age} ปี").pack(anchor='w', padx=10)
            
        tk.Label(self, text="\nรายวิชาที่ลงทะเบียนแล้ว", font=("Helvetica", 12)).pack(pady=10)
        
        if registered_subjects.empty:
            tk.Label(self, text="ยังไม่มีวิชาที่ลงทะเบียน").pack()
        else:
            columns = ('รหัสวิชา', 'ชื่อวิชา', 'หน่วยกิต', 'เกรด')
            self.tree = ttk.Treeview(self, columns=columns, show='headings')
            for col in columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, anchor='center', width=120)
            
            for index, row in registered_subjects.iterrows():
                grade = row['grade'] if pd.notna(row['grade']) else "ยังไม่ได้กรอก"
                self.tree.insert('', tk.END, values=(row['subject_id'], row['subject_name'], row['credits'], grade))
            self.tree.pack(fill="both", expand=True, padx=10, pady=10)

class GradeEntryFrame(tk.Frame):
    def __init__(self, master, controller, subject_name, registered_students_df):
        super().__init__(master)
        self.controller = controller
        self.registered_students_df = registered_students_df
        self.subject_id = None
        
        tk.Label(self, text=f"หน้ากรอกเกรดสำหรับวิชา: {subject_name}", font=("Helvetica", 16)).pack(pady=10)
        
        # แสดงจำนวนนักเรียนที่ลงทะเบียน
        tk.Label(self, text=f"จำนวนนักเรียนที่ลงทะเบียน: {len(registered_students_df)} คน", font=("Helvetica", 12)).pack()
        
        tk.Button(self, text="กลับไปหน้าแอดมิน", command=self.controller.show_admin_dashboard).pack(anchor='w', padx=10, pady=5)
        
        if registered_students_df.empty:
            tk.Label(self, text="ยังไม่มีนักเรียนลงทะเบียนในวิชานี้").pack()
        else:
            # สร้างตารางเพื่อแสดงรายชื่อนักเรียน
            columns = ('รหัสนักเรียน', 'ชื่อ', 'นามสกุล', 'เกรดปัจจุบัน')
            self.tree = ttk.Treeview(self, columns=columns, show='headings')
            
            for col in columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, anchor='center', width=120)
                
            self.tree.pack(fill="both", expand=True, padx=10, pady=10)

            for index, row in registered_students_df.iterrows():
                student_id = row['student_id']
                item_id = self.tree.insert('', tk.END, values=(student_id, row['first_name'], row['last_name'], row['grade']))
            
            self.tree.bind('<<TreeviewSelect>>', self.on_item_select) # เพิ่ม event handler เมื่อมีการเลือกแถว
            
            # ส่วนสำหรับกรอกเกรด
            grade_entry_frame = tk.Frame(self)
            grade_entry_frame.pack(pady=10)
            
            tk.Label(grade_entry_frame, text="รหัสนักเรียน:").pack(side='left')
            self.student_id_entry = tk.Entry(grade_entry_frame, state='readonly')
            self.student_id_entry.pack(side='left', padx=5)
            
            tk.Label(grade_entry_frame, text="เกรด:").pack(side='left')
            self.grade_entry = tk.Entry(grade_entry_frame)
            self.grade_entry.pack(side='left', padx=5)
            
            tk.Button(grade_entry_frame, text="บันทึกเกรด", command=self.save_grade).pack(side='left', padx=10)

    def on_item_select(self, event):
        """Handle the event when a row is selected in the Treeview."""
        selected_item = self.tree.focus()
        if selected_item:
            values = self.tree.item(selected_item, 'values')
            student_id = values[0]
            current_grade = values[3]
            
            self.student_id_entry.config(state='normal')
            self.student_id_entry.delete(0, tk.END)
            self.student_id_entry.insert(0, student_id)
            self.student_id_entry.config(state='readonly')
            
            self.grade_entry.delete(0, tk.END)
            self.grade_entry.insert(0, current_grade if pd.notna(current_grade) else "")

    def save_grade(self):
        student_id_str = self.student_id_entry.get()
        grade = self.grade_entry.get().strip().upper()
        
        if student_id_str and grade:
            self.controller.update_grade_single_student(int(student_id_str), grade)
        else:
            self.controller.view.show_message("ข้อผิดพลาด", "กรุณาเลือกนักเรียนและกรอกเกรด")

class StudentProfileFrame(tk.Frame):
    def __init__(self, master, controller, student_info, registered_subjects):
        super().__init__(master)
        self.controller = controller
        
        tk.Label(self, text="หน้าประวัตินักเรียน", font=("Helvetica", 16)).pack(pady=10)
        tk.Button(self, text="ออกจากระบบ", command=self.controller.logout).pack(pady=5, padx=10, anchor='e')
        
        # แสดงข้อมูลนักเรียน
        info_frame = tk.Frame(self)
        info_frame.pack(pady=5)
        tk.Label(info_frame, text=f"รหัสนักเรียน: {student_info['student_id']}").pack(anchor='w')
        tk.Label(info_frame, text=f"ชื่อ: {student_info['prefix']}{student_info['first_name']} {student_info['last_name']}").pack(anchor='w')
        tk.Label(info_frame, text=f"โรงเรียน: {student_info['current_school']}").pack(anchor='w')

        # แสดงรายวิชาที่ลงทะเบียน
        tk.Label(self, text="\n--- รายวิชาที่ลงทะเบียนและเกรด ---").pack()
        
        columns = ('ชื่อวิชา', 'เกรด')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        if not registered_subjects.empty:
            for index, row in registered_subjects.iterrows():
                self.tree.insert('', tk.END, values=(row['subject_name'], row['grade']))

        tk.Button(self, text="ลงทะเบียนเรียน", command=lambda: self.controller.show_registration_page()).pack(pady=10)

class RegistrationFrame(tk.Frame):
    def __init__(self, master, controller, available_subjects):
        super().__init__(master)
        self.controller = controller
        
        tk.Label(self, text="หน้าลงทะเบียนเรียน", font=("Helvetica", 16)).pack(pady=10)
        tk.Button(self, text="กลับ", command=self.controller.show_student_profile).pack(anchor='w', padx=10, pady=5)
        
        if available_subjects.empty:
            tk.Label(self, text="ไม่มีวิชาที่สามารถลงทะเบียนได้ในขณะนี้").pack()
        else:
            # สร้างตารางเพื่อแสดงรายละเอียดวิชาที่ยังไม่ได้ลงทะเบียน
            columns = ('รหัสวิชา', 'ชื่อวิชา', 'หน่วยกิต', 'วิชาบังคับก่อน')
            self.tree = ttk.Treeview(self, columns=columns, show='headings')
            
            for col in columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, anchor='center', width=150) # ปรับขนาดคอลัมน์
                
            self.tree.pack(fill="both", expand=True, padx=10, pady=10)
            
            for index, row in available_subjects.iterrows():
                prereq_id = row['prerequisite_subject_id'] if pd.notna(row['prerequisite_subject_id']) else "ไม่มี"
                self.tree.insert('', tk.END, values=(row['subject_id'], row['subject_name'], row['credits'], prereq_id))
                
            # ส่วนสำหรับรับ Input เพื่อลงทะเบียน
            input_frame = tk.Frame(self)
            input_frame.pack(pady=10)
            
            tk.Label(input_frame, text="ป้อนรหัสวิชาที่ต้องการลงทะเบียน:").pack(side='left', padx=5)
            self.subject_id_entry = tk.Entry(input_frame)
            self.subject_id_entry.pack(side='left', padx=5)
            
            tk.Button(input_frame, text="ลงทะเบียน", command=self.register_subject).pack(side='left', padx=5)

    def register_subject(self):
        subject_id = self.subject_id_entry.get()
        if subject_id:
            try:
                self.controller.register_subject(int(subject_id))
            except ValueError:
                self.controller.view.show_message("ข้อผิดพลาด", "กรุณาป้อนรหัสวิชาเป็นตัวเลขที่ถูกต้อง")