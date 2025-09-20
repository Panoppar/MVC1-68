import pandas as pd

class Model:
    def __init__(self):
        # โหลดข้อมูลจากไฟล์ CSV
        self.students = pd.read_csv('data/students.csv')
        self.subjects = pd.read_csv('data/subjects.csv')
        self.subject_structure = pd.read_csv('data/subject_structure.csv')
        self.registered_subjects = pd.read_csv('data/registered_subject.csv')

    def get_all_students(self):
        return self.students

    def get_student_by_id(self, student_id):
        return self.students[self.students['student_id'] == student_id].iloc[0]

    def get_registered_subjects_by_student_id(self, student_id):
        # รวมข้อมูลวิชาที่ลงทะเบียนกับข้อมูลวิชาจริง
        registered = self.registered_subjects[self.registered_subjects['student_id'] == student_id]
        return pd.merge(registered, self.subjects, on='subject_id', how='left')

    def get_available_subjects_for_student(self, student_id):
        student = self.get_student_by_id(student_id)
        student_course_id = student['course_id']
        
        # หาวิชาทั้งหมดในหลักสูตรของนักเรียน
        required_subjects = self.subject_structure[self.subject_structure['course_id'] == student_course_id]
        
        # หาวิชาที่นักเรียนลงทะเบียนแล้ว
        registered_ids = self.registered_subjects[self.registered_subjects['student_id'] == student_id]['subject_id'].tolist()
        
        # หาวิชาที่ยังไม่ได้ลงทะเบียน
        available_ids = required_subjects[~required_subjects['required_subject_id'].isin(registered_ids)]['required_subject_id'].tolist()
        
        # ดึงรายละเอียดวิชาที่ยังไม่ได้ลงทะเบียน
        return self.subjects[self.subjects['subject_id'].isin(available_ids)]

    def register_subject(self, student_id, subject_id):
        # ตรวจสอบวิชาบังคับก่อน (Business Rule)
        subject_info = self.subjects[self.subjects['subject_id'] == subject_id].iloc[0]
        prerequisite_id = subject_info['prerequisite_subject_id']
        
        if not pd.isna(prerequisite_id):
            # ตรวจสอบว่านักเรียนได้เกรดวิชาบังคับก่อนหรือยัง
            prereq_grade = self.registered_subjects[
                (self.registered_subjects['student_id'] == student_id) & 
                (self.registered_subjects['subject_id'] == prerequisite_id)
            ]['grade']
            
            if prereq_grade.empty or prereq_grade.iloc[0] in ['F']:
                return False, "ไม่สามารถลงทะเบียนได้: ต้องผ่านวิชาบังคับก่อน"

        # เพิ่มข้อมูลการลงทะเบียนใหม่
        new_reg = pd.DataFrame([{'student_id': student_id, 'subject_id': subject_id, 'grade': None}])
        self.registered_subjects = pd.concat([self.registered_subjects, new_reg], ignore_index=True)
        self.registered_subjects.to_csv('data/registered_subject.csv', index=False)
        return True, "ลงทะเบียนสำเร็จ"

    def get_students_for_subject(self, subject_id):
        # หานักเรียนที่ลงทะเบียนในวิชาที่เลือก
        students_in_subject = self.registered_subjects[self.registered_subjects['subject_id'] == subject_id]
        # รวมข้อมูลนักเรียนเพื่อแสดงผล
        return pd.merge(students_in_subject, self.students, on='student_id', how='left')
    
    def update_grade(self, student_id, subject_id, grade):
        # อัปเดตเกรดในตาราง RegisteredSubject
        self.registered_subjects.loc[
            (self.registered_subjects['student_id'] == student_id) & 
            (self.registered_subjects['subject_id'] == subject_id),
            'grade'
        ] = grade
        self.registered_subjects.to_csv('data/registered_subject.csv', index=False)
        return True