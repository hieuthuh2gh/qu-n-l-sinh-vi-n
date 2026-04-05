class User: # Định nghĩa khuôn mẫu cho người dùng (Giáo viên, Admin, Sinh viên)
    def __init__(self, username, password, role, subjects=None): # Hàm khởi tạo đối tượng khi có người đăng nhập/đăng ký
        self.username = username # Lưu tên định danh
        self.password = password # Lưu mật khẩu
        self.role = role # Phân quyền (admin, teacher, student)
        # Danh sách các môn giáo viên được phép quản lý
        self.subjects = subjects if subjects else [] # Lưu các môn được phân công, nếu không truyền thì là mảng rỗng

    def to_csv_row(self): # Chuyển đối tượng thành mảng chuỗi để dễ dàng ghi xuống file .csv
        # Lưu danh sách môn học thành chuỗi cách nhau bằng dấu '|'
        subjects_str = "|".join(self.subjects) # Nối các môn lại thành 1 đoạn văn bản (VD: "python|jp")
        return [self.username, self.password, self.role, subjects_str] # Trả về mảng 4 phần tử

# Giữ nguyên class Student bên dưới...

class Student: # Định nghĩa khuôn mẫu tính toán cho Sinh viên
    def __init__(self, student_id, name, grades=None): # Khởi tạo thông tin định danh và bảng điểm
        self.student_id = student_id # Mã số sinh viên
        self.name = name # Tên sinh viên
        if grades is None: # Nếu sinh viên mới toanh, chưa có điểm:
            self.grades = { # Tạo ngay một từ điển chứa điểm trắng (0) cho 5 môn học
                sub: {'10_1': 0.0, '10_2': 0.0, '20': 0.0, '60': 0.0, 'abs': 0}
                for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']
            }
        else: # Nếu đọc từ file lên đã có điểm
            self.grades = grades # Lưu thẳng bảng điểm đó vào đối tượng

    def to_csv_row(self): # Chuẩn bị dòng dữ liệu để ghi đè vào file lưu trữ
        row = [self.student_id, self.name] # Khởi tạo danh sách bắt đầu với Mã và Tên
        for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']: # Lướt qua đủ 5 môn
            g = self.grades[sub] # Lấy dữ liệu điểm của môn hiện hành
            row.extend([g['10_1'], g['10_2'], g['20'], g['60'], g['abs']]) # Kéo dài mảng với các cột điểm và số buổi vắng
        return row # Trả về hàng chuẩn bị ghi

    def get_subject_gpa_10(self, subject, total_sessions): # Tuyệt kỹ tính điểm hệ 10 cho 1 môn
        g = self.grades[subject] # Trích xuất điểm môn đó
        total = total_sessions.get(subject, 15) # Lấy tổng số buổi học quy định của môn (mặc định 15)
        if total > 0 and (g['abs'] / total) > 0.2: # Xét luật: Vắng mặt lớn hơn 20% tổng số buổi
            return 0.0 # Cấm thi, lập tức nhận con 0
        return (g['10_1'] * 0.1) + (g['10_2'] * 0.1) + (g['20'] * 0.2) + (g['60'] * 0.6) # Tính tổng điểm áp dụng trọng số

    def get_subject_gpa_4(self, subject, total_sessions): # Tuyệt kỹ quy đổi hệ 4 cho 1 môn
        score_10 = self.get_subject_gpa_10(subject, total_sessions) # Lấy kết quả hệ 10 đã tính ở trên
        total = total_sessions.get(subject, 15) # Gọi lại số buổi học
        if total > 0 and (self.grades[subject]['abs'] / total) > 0.2: # Xác nhận lại án cấm thi
            return 0.0 # Cấm thi thì auto 0 hệ 4
            
        if score_10 >= 8.5: return 4.0   # Mức A
        elif score_10 >= 8.0: return 3.5 # Mức B+
        elif score_10 >= 7.0: return 3.0 # Mức B
        elif score_10 >= 6.5: return 2.5 # Mức C+
        elif score_10 >= 5.5: return 2.0 # Mức C
        elif score_10 >= 5.0: return 1.5 # Mức D+
        elif score_10 >= 4.0: return 1.0 # Mức D
        else: return 0.0                 # Mức F, trượt môn

    def get_overall_gpa(self, total_sessions): # Hàm xét GPA toàn bộ các môn học
        subjects = ['python', 'xstk', 'trr2', 'jp', 'lttt'] # Danh sách môn
        total_gpa = sum(self.get_subject_gpa_4(sub, total_sessions) for sub in subjects) # Cộng dồn điểm hệ 4 của từng môn
        return round(total_gpa / len(subjects), 2) # Chia đều lấy trung bình chung, làm tròn 2 chữ số

    # TUYỆT KĨ PHÂN LOẠI
    def get_classification(self, total_sessions): # Đánh giá học lực tổng quan
        gpa = self.get_overall_gpa(total_sessions) # Gọi hàm lấy GPA tổng ở trên
        if gpa >= 3.6: return "Xuất sắc 🌟" # Danh hiệu cao nhất
        elif gpa >= 3.2: return "Giỏi 🏅" # Danh hiệu Giỏi
        elif gpa >= 2.5: return "Khá 📘" # Danh hiệu Khá
        else: return "Trung bình - Yếu ⚠️" # Danh sách báo động
# class User:
#     def __init__(self, username, password, role, subjects=None):
#         self.username = username
#         self.password = password
#         self.role = role
#         # Danh sách các môn giáo viên được phép quản lý
#         self.subjects = subjects if subjects else []

#     def to_csv_row(self):
#         # Lưu danh sách môn học thành chuỗi cách nhau bằng dấu '|'
#         subjects_str = "|".join(self.subjects)
#         return [self.username, self.password, self.role, subjects_str]

# # Giữ nguyên class Student bên dưới...

# class Student:
#     def __init__(self, student_id, name, grades=None):
#         self.student_id = student_id
#         self.name = name
#         if grades is None:
#             self.grades = {
#                 sub: {'10_1': 0.0, '10_2': 0.0, '20': 0.0, '60': 0.0, 'abs': 0}
#                 for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']
#             }
#         else:
#             self.grades = grades

#     def to_csv_row(self):
#         row = [self.student_id, self.name]
#         for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']:
#             g = self.grades[sub]
#             row.extend([g['10_1'], g['10_2'], g['20'], g['60'], g['abs']])
#         return row

#     def get_subject_gpa_10(self, subject, total_sessions):
#         g = self.grades[subject]
#         total = total_sessions.get(subject, 15)
#         if total > 0 and (g['abs'] / total) > 0.2:
#             return 0.0 
#         return (g['10_1'] * 0.1) + (g['10_2'] * 0.1) + (g['20'] * 0.2) + (g['60'] * 0.6)

#     def get_subject_gpa_4(self, subject, total_sessions):
#         score_10 = self.get_subject_gpa_10(subject, total_sessions)
#         total = total_sessions.get(subject, 15)
#         if total > 0 and (self.grades[subject]['abs'] / total) > 0.2:
#             return 0.0
            
#         if score_10 >= 8.5: return 4.0   
#         elif score_10 >= 8.0: return 3.5 
#         elif score_10 >= 7.0: return 3.0 
#         elif score_10 >= 6.5: return 2.5 
#         elif score_10 >= 5.5: return 2.0 
#         elif score_10 >= 5.0: return 1.5 
#         elif score_10 >= 4.0: return 1.0 
#         else: return 0.0                 

#     def get_overall_gpa(self, total_sessions):
#         subjects = ['python', 'xstk', 'trr2', 'jp', 'lttt']
#         total_gpa = sum(self.get_subject_gpa_4(sub, total_sessions) for sub in subjects)
#         return round(total_gpa / len(subjects), 2)

#     # TUYỆT KĨ PHÂN LOẠI
#     def get_classification(self, total_sessions):
#         gpa = self.get_overall_gpa(total_sessions)
#         if gpa >= 3.6: return "Xuất sắc 🌟"
#         elif gpa >= 3.2: return "Giỏi 🏅"
#         elif gpa >= 2.5: return "Khá 📘"
#         else: return "Trung bình - Yếu ⚠️"