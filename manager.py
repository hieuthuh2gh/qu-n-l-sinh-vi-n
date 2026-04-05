import csv # Thư viện để làm việc với bảng tính định dạng biến phẩy (CSV)
import os # Thư viện giao tiếp hệ điều hành để kiểm tra tệp tin
import json # Thư viện mã hóa/giải mã cấu trúc dữ liệu JSON
from models import Student, User # Nạp quân trang (các class) từ kho models

class DataManager: # Bộ não quản lý trung tâm
    def __init__(self): # Hàm khởi tạo bộ nhớ khi ứng dụng chạy
        self.students = [] # Lưu toàn bộ danh sách sinh viên vào RAM
        self.users = [] # Lưu toàn bộ tài khoản vào RAM
        self.student_file = "data.csv" # Tên file chứa điểm
        self.user_file = "users.csv" # Tên file chứa tài khoản
        self.config_file = "config.json" # Tên file cấu hình thiết lập buổi học
        self.timetable_file = "timetable.json" # Tên file lưu thời khóa biểu
        self.current_user = None # Biến ghi nhớ "Ai đang sử dụng hệ thống?"
        
        self.total_sessions = {'python': 15, 'xstk': 15, 'trr2': 15, 'jp': 15, 'lttt': 15} # Số buổi học chuẩn nếu chưa có cấu hình
        self.timetable_data = {} # Bộ nhớ trống cho TKB
        
        self.load_config() # Tự động lục tìm cấu hình cũ
        self.load_timetable() # Tự động nạp TKB

    def load_config(self): # Hàm đọc file cấu hình
        if os.path.exists(self.config_file): # Kiểm tra file có tồn tại trên đĩa cứng không
            with open(self.config_file, 'r', encoding='utf-8') as f: # Mở file để đọc, định dạng chữ tiếng Việt
                self.total_sessions = json.load(f) # Giải mã nội dung JSON và lưu đè lên biến mặc định

    def save_config(self, new_sessions): # Lưu cấu hình mới
        self.total_sessions = new_sessions # Thay đổi trong RAM trước
        with open(self.config_file, 'w', encoding='utf-8') as f: # Mở đè file để ghi
            json.dump(self.total_sessions, f) # Kết xuất từ điển ra định dạng văn bản JSON

    def load_timetable(self): # Đọc thời khóa biểu
        if os.path.exists(self.timetable_file): # Nếu file TKB có sẵn
            with open(self.timetable_file, 'r', encoding='utf-8') as f: # Mở để đọc
                self.timetable_data = json.load(f) # Nạp dữ liệu vào biến

    def save_timetable(self, data): # Lưu TKB do Admin sắp xếp
        self.timetable_data = data # Đổi dữ liệu RAM
        with open(self.timetable_file, 'w', encoding='utf-8') as f: # Mở đè file TKB
            json.dump(self.timetable_data, f, ensure_ascii=False, indent=4) # Lưu JSON chuẩn hóa, thụt lề 4 space cho đẹp mắt và không hỏng dấu Tiếng Việt

    def load_users(self): # Đọc tệp người dùng
        self.users.clear() # Xóa cạch RAM cũ phòng lỗi
        if os.path.exists(self.user_file): # Nếu tồn tại file user
            with open(self.user_file, 'r', encoding='utf-8') as f: # Mở đọc
                reader = csv.reader(f) # Tạo đối tượng quét file CSV
                next(reader, None) # Bỏ qua dòng chữ tiêu đề cột đầu tiên
                for row in reader: # Duyệt từng hàng
                    if len(row) >= 3: # Đảm bảo dữ liệu không bị cụt (phải có user, pass, role)
                        # Tương thích với file csv cũ chưa có cột môn học
                        subjects = row[3].split('|') if len(row) > 3 and row[3] else [] # Tách chuỗi môn học thành mảng, nếu không có thì để mảng trống
                        self.users.append(User(row[0], row[1], row[2], subjects)) # Khởi tạo class User và nhét vào RAM
        
        if not any(u.role == 'admin' for u in self.users): # Chống trường hợp mất sạch admin
            self.users.append(User("admin", "admin", "admin", [])) # Sinh ra admin tối cao mặc định
            self.save_users() # Viết xuống đĩa để ghi nhớ

    def save_users(self): # Lệnh đóng dấu lưu tài khoản xuống file
        with open(self.user_file, 'w', encoding='utf-8', newline='') as f: # Mở ghi, xóa rỗng khoảng cách dòng thừa
            writer = csv.writer(f) # Máy ghi CSV
            writer.writerow(['Username', 'Password', 'Role', 'Subjects']) # Ép dòng Header lên đầu
            for u in self.users: # Duyệt RAM
                writer.writerow(u.to_csv_row()) # Nhả từng dòng CSV xuống file

    def register(self, username, password, role, subjects=None): # Lệnh cấp phát tài khoản
        for u in self.users: # Quét danh sách hiện tại
            if u.username == username: # Phát hiện kẻ mạo danh trùng tên
                return False, "Tài khoản này đã tồn tại!" # Lập tức từ chối
        self.users.append(User(username, password, role, subjects or [])) # Tạo đối tượng User mới đưa vào mảng
        self.save_users() # Bắt buộc ghi nhớ vào đĩa cứng
        return True, "Cấp tài khoản thành công!" # Phản hồi thành công

    def login(self, username, password): # Nghi thức nhập môn
        for u in self.users: # Lục soát các thẻ bài
            if u.username == username and u.password == password: # Nếu cả tên và pass đều khớp
                self.current_user = u # Ấn định chức danh đang tại vị
                return True, u.role # Báo thành công, lật bài chức danh (role) để UI xử lý cấp quyền
        return False, "Tên hoặc mật mã không đúng!" # Xua đuổi kẻ vãng lai

    def logout(self): # Treo ấn từ quan
        self.current_user = None # Khỏa lấp biến ghi nhớ người dùng

    def load_students(self): # Mở kho chứa sổ sách học viên
        self.students.clear() # Xóa mảng cũ
        if os.path.exists(self.student_file): # Nếu sổ sách còn tồn tại trên ổ cứng
            with open(self.student_file, 'r', encoding='utf-8') as f: # Mở ra
                reader = csv.reader(f) # Người quét sách
                next(reader, None) # Bỏ qua trang bìa (Header)
                for row in reader: # Duyệt từng dòng điểm
                    if len(row) < 2: continue # Bỏ qua các trang lỗi mờ chữ thiếu ID/Name
                    sid, name = row[0], row[1] # Gán ID và Tên
                    grades = {sub: {'10_1': 0.0, '10_2': 0.0, '20': 0.0, '60': 0.0, 'abs': 0} # Trải thảm bộ điểm 0 sẵn cho 5 môn
                              for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']}
                    
                    # Bọc Try-Except để chống văng app nếu file cũ bị lỗi hoặc thiếu cột
                    if len(row) >= 27: # Chắc chắn file cũ có đủ 27 cột dữ liệu (2 cho id+tên, 25 cho 5 môn * 5 đầu điểm)
                        try:
                            idx = 2 # Con trỏ bắt đầu từ cột điểm thứ 3
                            for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']: # Lướt qua 5 môn
                                grades[sub] = { # Nhặt số liệu từ cột đắp vào từ điển điểm số
                                    '10_1': float(row[idx] or 0), '10_2': float(row[idx+1] or 0),
                                    '20': float(row[idx+2] or 0), '60': float(row[idx+3] or 0),
                                    'abs': int(row[idx+4] or 0)
                                }
                                idx += 5 # Lùi con trỏ thêm 5 nhịp sang môn tiếp theo
                        except ValueError:
                            pass # Nếu vô tình đọc phải lỗi chữ ở ô điểm, kệ nó lấy mặc định là 0
                            
                    self.students.append(Student(sid, name, grades)) # Ghép linh hồn (bảng điểm) và thể xác (ID/Tên) thành Object vứt vào kho RAM

    def save_students(self): # Gói ghém cất sổ sách sinh viên
        with open(self.student_file, 'w', encoding='utf-8', newline='') as f: # Mở file điểm để ghi đè
            writer = csv.writer(f) # Người ghi sách
            headers = ['ID', 'Name'] # Đặt tiêu đề
            for sub in ['Python', 'XSTK', 'TRR2', 'JP', 'LTTT']: # Đắp thêm tiêu đề chi tiết cho các môn
                headers.extend([f'{sub}_10_1', f'{sub}_10_2', f'{sub}_20', f'{sub}_60', f'{sub}_Abs'])
            writer.writerow(headers) # Đóng ấn Header lên dòng đầu file
            for s in self.students: # Duyệt toàn quân
                writer.writerow(s.to_csv_row()) # Đổ thông tin xuống thành các dòng phẩy chuẩn mực

    def add_student(self, student_id, name): # Kết nạp đệ tử mới
        for s in self.students: # Xét duyệt toàn quân hiện hữu
            if s.student_id == student_id: # Phát hiện ID bị trùng
                return False, "Mã ID này đã tồn tại!" # Lập tức chặn lại
        self.students.append(Student(student_id, name)) # Nếu qua cửa, tạo profile mới toanh
        # Sinh viên không quản lý môn nào nên subjects = []
        self.register(student_id, student_id, "student", []) # Đồng thời khắc luôn một tấm lệnh bài (account) riêng với pass bằng ID
        self.save_students() # Lưu sự thay đổi vào sổ gốc
        return True, f"Thêm sinh viên thành công!\n- Tài khoản: {student_id}\n- Mật khẩu: {student_id}" # Báo tin vui

    def edit_student_subject(self, student_id, subject, p10_1, p10_2, p20, p60, absences): # Giám khảo chấm điểm
        try:
            danh_sach_diem = [float(p10_1), float(p10_2), float(p20), float(p60)] # Cố gắng ép kiểu số thực
            for diem in danh_sach_diem: # Rà soát từng con số
                if diem < 0.0 or diem > 10.0: # Kiểm tra dị thường
                    return False, "Phạm quy! Điểm thành phần phải từ 0 đến 10." # Chặn đứng sự man trá
        except ValueError:
            return False, "Điểm số phải là con số hợp lệ!" # Đề phòng chúa công/giáo đầu gõ chữ abc thay vì số

        for s in self.students: # Soi vào sổ điểm
            if s.student_id == student_id: # Tìm được kẻ có ID trùng khớp
                s.grades[subject]['10_1'] = float(p10_1) # Ban phát điểm thành phần 1
                s.grades[subject]['10_2'] = float(p10_2) # Ban phát điểm thành phần 2
                s.grades[subject]['20'] = float(p20) # Ban phát điểm giữa kì
                s.grades[subject]['60'] = float(p60) # Ban phát điểm cuối kì
                s.grades[subject]['abs'] = int(absences) # Cập nhật án phạt vắng học
                self.save_students() # Đóng mộc lưu ngay xuống đĩa cứng
                return True, "Cập nhật điểm thành công." # Báo công
        return False, "Không tìm thấy sinh viên này!" # Trượt ID

    def delete_student(self, student_id): # Lệnh trảm tử hình sinh viên
        initial_len = len(self.students) # Đếm số lượng đầu người hiện có
        self.students = [s for s in self.students if s.student_id != student_id] # Tái tạo danh sách, lọc vứt đi kẻ bị gọi tên
        if len(self.students) < initial_len: # Nếu tổng số đầu người bị hụt đi (nghĩa là đã trảm thành công)
            self.save_students() # Lưu sự hi sinh đó vào lịch sử
            return True # Báo tin
        return False # Tên ngỗ nghịch chưa từng tồn tại, trảm thất bại
# import csv
# import os
# import json
# from models import Student, User

# class DataManager:
#     def __init__(self):
#         self.students = []
#         self.users = []
#         self.student_file = "data.csv"
#         self.user_file = "users.csv"
#         self.config_file = "config.json"
#         self.timetable_file = "timetable.json"
#         self.current_user = None
        
#         self.total_sessions = {'python': 15, 'xstk': 15, 'trr2': 15, 'jp': 15, 'lttt': 15}
#         self.timetable_data = {}
        
#         self.load_config()
#         self.load_timetable()

#     def load_config(self):
#         if os.path.exists(self.config_file):
#             with open(self.config_file, 'r', encoding='utf-8') as f:
#                 self.total_sessions = json.load(f)

#     def save_config(self, new_sessions):
#         self.total_sessions = new_sessions
#         with open(self.config_file, 'w', encoding='utf-8') as f:
#             json.dump(self.total_sessions, f)

#     def load_timetable(self):
#         if os.path.exists(self.timetable_file):
#             with open(self.timetable_file, 'r', encoding='utf-8') as f:
#                 self.timetable_data = json.load(f)

#     def save_timetable(self, data):
#         self.timetable_data = data
#         with open(self.timetable_file, 'w', encoding='utf-8') as f:
#             json.dump(self.timetable_data, f, ensure_ascii=False, indent=4)

#     def load_users(self):
#         self.users.clear()
#         if os.path.exists(self.user_file):
#             with open(self.user_file, 'r', encoding='utf-8') as f:
#                 reader = csv.reader(f)
#                 next(reader, None)
#                 for row in reader:
#                     if len(row) >= 3:
#                         # Tương thích với file csv cũ chưa có cột môn học
#                         subjects = row[3].split('|') if len(row) > 3 and row[3] else []
#                         self.users.append(User(row[0], row[1], row[2], subjects))
        
#         if not any(u.role == 'admin' for u in self.users):
#             self.users.append(User("admin", "admin", "admin", []))
#             self.save_users()

#     def save_users(self):
#         with open(self.user_file, 'w', encoding='utf-8', newline='') as f:
#             writer = csv.writer(f)
#             writer.writerow(['Username', 'Password', 'Role', 'Subjects'])
#             for u in self.users:
#                 writer.writerow(u.to_csv_row())

#     def register(self, username, password, role, subjects=None):
#         for u in self.users:
#             if u.username == username:
#                 return False, "Tài khoản này đã tồn tại!"
#         self.users.append(User(username, password, role, subjects or []))
#         self.save_users()
#         return True, "Cấp tài khoản thành công!"

#     def login(self, username, password):
#         for u in self.users:
#             if u.username == username and u.password == password:
#                 self.current_user = u
#                 return True, u.role
#         return False, "Tên hoặc mật mã không đúng!"

#     def logout(self):
#         self.current_user = None

#     def load_students(self):
#         self.students.clear()
#         if os.path.exists(self.student_file):
#             with open(self.student_file, 'r', encoding='utf-8') as f:
#                 reader = csv.reader(f)
#                 next(reader, None)
#                 for row in reader:
#                     if len(row) < 2: continue
#                     sid, name = row[0], row[1]
#                     grades = {sub: {'10_1': 0.0, '10_2': 0.0, '20': 0.0, '60': 0.0, 'abs': 0}
#                               for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']}
                    
#                     # Bọc Try-Except để chống văng app nếu file cũ bị lỗi hoặc thiếu cột
#                     if len(row) >= 27:
#                         try:
#                             idx = 2
#                             for sub in ['python', 'xstk', 'trr2', 'jp', 'lttt']:
#                                 grades[sub] = {
#                                     '10_1': float(row[idx] or 0), '10_2': float(row[idx+1] or 0),
#                                     '20': float(row[idx+2] or 0), '60': float(row[idx+3] or 0),
#                                     'abs': int(row[idx+4] or 0)
#                                 }
#                                 idx += 5
#                         except ValueError:
#                             pass # Nếu dữ liệu hỏng, tự động coi như 0 điểm
                            
#                     self.students.append(Student(sid, name, grades))

#     def save_students(self):
#         with open(self.student_file, 'w', encoding='utf-8', newline='') as f:
#             writer = csv.writer(f)
#             headers = ['ID', 'Name']
#             for sub in ['Python', 'XSTK', 'TRR2', 'JP', 'LTTT']:
#                 headers.extend([f'{sub}_10_1', f'{sub}_10_2', f'{sub}_20', f'{sub}_60', f'{sub}_Abs'])
#             writer.writerow(headers)
#             for s in self.students:
#                 writer.writerow(s.to_csv_row())

#     def add_student(self, student_id, name):
#         for s in self.students:
#             if s.student_id == student_id:
#                 return False, "Mã ID này đã tồn tại!"
#         self.students.append(Student(student_id, name))
#         # Sinh viên không quản lý môn nào nên subjects = []
#         self.register(student_id, student_id, "student", []) 
#         self.save_students()
#         return True, f"Thêm sinh viên thành công!\n- Tài khoản: {student_id}\n- Mật khẩu: {student_id}"

#     def edit_student_subject(self, student_id, subject, p10_1, p10_2, p20, p60, absences):
#         try:
#             danh_sach_diem = [float(p10_1), float(p10_2), float(p20), float(p60)]
#             for diem in danh_sach_diem:
#                 if diem < 0.0 or diem > 10.0:
#                     return False, "Phạm quy! Điểm thành phần phải từ 0 đến 10."
#         except ValueError:
#             return False, "Điểm số phải là con số hợp lệ!"

#         for s in self.students:
#             if s.student_id == student_id:
#                 s.grades[subject]['10_1'] = float(p10_1)
#                 s.grades[subject]['10_2'] = float(p10_2)
#                 s.grades[subject]['20'] = float(p20)
#                 s.grades[subject]['60'] = float(p60)
#                 s.grades[subject]['abs'] = int(absences)
#                 self.save_students()
#                 return True, "Cập nhật điểm thành công."
#         return False, "Không tìm thấy sinh viên này!"

#     def delete_student(self, student_id):
#         initial_len = len(self.students)
#         self.students = [s for s in self.students if s.student_id != student_id]
#         if len(self.students) < initial_len:
#             self.save_students()
#             return True
#         return False