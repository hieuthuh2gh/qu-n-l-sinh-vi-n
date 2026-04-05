import random
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QComboBox,
                             QTableWidgetItem, QMessageBox, QHeaderView, QDialog,
                             QFrame, QAbstractItemView, QStackedWidget, QFormLayout, QDialogButtonBox,
                             QTabWidget, QTextBrowser)
from PyQt5.QtCore import Qt, QTimer, QSize, QUrl
from PyQt5.QtGui import QPainter, QColor, QMovie
from PyQt5.QtMultimedia import QMediaPlayer, QMediaPlaylist, QMediaContent
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QComboBox,
                             QTableWidgetItem, QMessageBox, QHeaderView, QDialog,
                             QFrame, QAbstractItemView, QStackedWidget, QFormLayout, QDialogButtonBox,
                             QTabWidget, QTextBrowser, QCheckBox) # <-- Thêm QCheckBox ở đây
class ConfigDialog(QDialog):
    def __init__(self, current_sessions, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Cấu hình số buổi học (Admin)")
        self.setMinimumWidth(300)
        self.layout = QFormLayout(self)
        self.inputs = {}
        
        labels = {'python': 'Python', 'xstk': 'Xác suất thống kê', 
                  'trr2': 'Toán rời rạc 2', 'jp': 'Tiếng Nhật', 'lttt': 'Lý thuyết thông tin'}
        
        for key, label in labels.items():
            inp = QLineEdit(str(current_sessions.get(key, 15)))
            self.inputs[key] = inp
            self.layout.addRow(label, inp)
            
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)
        
    def get_data(self):
        try:
            return {k: int(v.text().strip()) for k, v in self.inputs.items()}
        except ValueError:
            return None

class SnowWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.snowflakes = []
        self.init_snow()
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_snow)
        self.timer.start(30) 

    def init_snow(self):
        self.snowflakes.clear()
        for _ in range(150): 
            self.snowflakes.append({
                'x': random.randint(0, 2000), 
                'y': random.randint(0, 1000),
                'radius': random.randint(2, 5),
                'speed': random.uniform(1.5, 3.5)
            })

    def update_snow(self):
        if not self.isVisible(): return
        for flake in self.snowflakes:
            flake['y'] += flake['speed']
            if flake['y'] > self.height():
                flake['y'] = -5
                flake['x'] = random.randint(0, self.width())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(255, 255, 255, 200)) 
        for flake in self.snowflakes:
            painter.drawEllipse(int(flake['x']), int(flake['y']), flake['radius'], flake['radius'])

class MainApp(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        
        self.playlist = QMediaPlaylist()
        music_url = QUrl.fromLocalFile("nhac_nen.mp3") 
        self.playlist.addMedia(QMediaContent(music_url))
        self.playlist.setPlaybackMode(QMediaPlaylist.Loop)

        self.player = QMediaPlayer()
        self.player.setPlaylist(self.playlist)
        self.player.setVolume(50) 
        self.player.play()

        self.background_label = QLabel(self)
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        
        self.gif_movie = QMovie("tải xuống.gif")
        self.gif_movie.setScaledSize(QSize(self.width(), self.height()))
        self.background_label.setMovie(self.gif_movie)
        self.gif_movie.start()
        self.background_label.lower()
        
        self.setWindowTitle("Hệ Thống Quản Lý Đa Môn")
        self.resize(1100, 750)

        self.stack = QStackedWidget(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        self.init_login_ui()
        self.init_register_ui()
        self.init_dashboard_ui()

        self.snow_widget = SnowWidget(self)
        self.snow_widget.resize(self.size())
        self.snow_widget.raise_()

        self.set_mode(is_login=True)
        self.stack.setCurrentIndex(0)

    def resizeEvent(self, event):
        if hasattr(self, 'background_label'):
            self.background_label.setGeometry(0, 0, event.size().width(), event.size().height())
        if hasattr(self, 'gif_movie'):
            self.gif_movie.setScaledSize(QSize(event.size().width(), event.size().height()))
        super().resizeEvent(event)

    def set_mode(self, is_login):
        if is_login:
            self.snow_widget.show()
            self.setStyleSheet(self.get_login_stylesheet())
        else:
            self.snow_widget.hide()
            self.setStyleSheet(self.get_normal_stylesheet())

    def init_login_ui(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)

        frame = QFrame()
        frame.setObjectName("authFrame")
        f_layout = QVBoxLayout(frame)
        f_layout.setSpacing(15)

        lbl = QLabel("🚪 CỔNG ĐĂNG NHẬP")
        lbl.setObjectName("titleLabel")
        lbl.setAlignment(Qt.AlignCenter)
        
        self.txt_log_user = QLineEdit()
        self.txt_log_user.setPlaceholderText("Tên đăng nhập")
        self.txt_log_pass = QLineEdit()
        self.txt_log_pass.setPlaceholderText("Mật khẩu")
        self.txt_log_pass.setEchoMode(QLineEdit.Password)

        btn_login = QPushButton("🔑 Đăng Nhập")
        btn_login.setObjectName("primaryButton")
        btn_login.clicked.connect(self.handle_login)

        f_layout.addWidget(lbl)
        f_layout.addWidget(self.txt_log_user)
        f_layout.addWidget(self.txt_log_pass)
        f_layout.addWidget(btn_login)
        
        layout.addWidget(frame)
        self.stack.addWidget(page)

    def init_register_ui(self):
        self.reg_page = QWidget()
        layout = QVBoxLayout(self.reg_page)
        layout.setAlignment(Qt.AlignCenter)

        frame = QFrame()
        frame.setObjectName("authFrame")
        f_layout = QVBoxLayout(frame)
        f_layout.setSpacing(15)

        lbl = QLabel("📜 CẤP PHÁT LỆNH BÀI")
        lbl.setObjectName("titleLabel")
        lbl.setAlignment(Qt.AlignCenter)
        
        self.txt_reg_user = QLineEdit()
        self.txt_reg_user.setPlaceholderText("Tên đăng nhập (Mã SV/GV)")
        self.txt_reg_pass = QLineEdit()
        self.txt_reg_pass.setPlaceholderText("Mật khẩu")

        self.cmb_role = QComboBox()
        self.cmb_role.addItems(["student", "teacher", "admin"])
        self.cmb_role.setStyleSheet("padding: 10px; border: 1.5px solid #D1D5DB; border-radius: 8px;")
        
        # --- THÊM KHUNG CHỌN MÔN HỌC ---
        self.subject_frame = QFrame()
        sub_layout = QVBoxLayout(self.subject_frame)
        sub_layout.setContentsMargins(0, 0, 0, 0)
        lbl_sub = QLabel("📚 Các môn được phép nhập điểm:")
        lbl_sub.setStyleSheet("font-weight: bold; color: #374151;")
        sub_layout.addWidget(lbl_sub)
        
        self.subject_checkboxes = {}
        subjects_map = {'python': 'Python', 'xstk': 'Xác suất thống kê', 
                        'trr2': 'Toán rời rạc 2', 'jp': 'Tiếng Nhật', 'lttt': 'Lý thuyết thông tin'}
        
        for key, label_text in subjects_map.items():
            chk = QCheckBox(label_text)
            self.subject_checkboxes[key] = chk
            sub_layout.addWidget(chk)
            
        self.subject_frame.setVisible(False)
        self.cmb_role.currentTextChanged.connect(lambda text: self.subject_frame.setVisible(text == "teacher"))
        # -------------------------------

        btn_reg = QPushButton("✍️ Tạo Tài Khoản")
        btn_reg.setObjectName("successButton")
        btn_reg.clicked.connect(self.handle_register)

        btn_go_dash = QPushButton("Quay lại màn hình chính")
        btn_go_dash.setStyleSheet("background: transparent; color: #3B82F6; font-weight: bold;")
        btn_go_dash.clicked.connect(lambda: self.stack.setCurrentIndex(2))

        f_layout.addWidget(lbl)
        f_layout.addWidget(self.txt_reg_user)
        f_layout.addWidget(self.txt_reg_pass)
        f_layout.addWidget(self.cmb_role)
        f_layout.addWidget(self.subject_frame) # Thêm khung chọn môn vào layout
        f_layout.addWidget(btn_reg)
        f_layout.addWidget(btn_go_dash)
        
        layout.addWidget(frame)
        self.stack.addWidget(self.reg_page)

    def init_dashboard_ui(self):
        self.dash_page = QWidget()
        main_layout = QVBoxLayout(self.dash_page)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        header_layout = QHBoxLayout()
        self.lbl_welcome = QLabel("🎓 HỆ THỐNG QUẢN LÝ")
        self.lbl_welcome.setObjectName("titleLabel")
        
        self.btn_config = QPushButton("⚙️ Cấu hình môn học")
        self.btn_config.setObjectName("primaryButton")
        self.btn_config.clicked.connect(self.open_config_dialog)
        
        self.btn_go_create_acc = QPushButton("Tạo Tài Khoản (Admin)")
        self.btn_go_create_acc.setObjectName("warningButton")
        self.btn_go_create_acc.clicked.connect(lambda: self.stack.setCurrentIndex(1))

        btn_logout = QPushButton("🚪 Thoát")
        btn_logout.setObjectName("dangerButton")
        btn_logout.clicked.connect(self.handle_logout)
        
        header_layout.addWidget(self.lbl_welcome)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_config)
        header_layout.addWidget(self.btn_go_create_acc)
        header_layout.addWidget(btn_logout)
        main_layout.addLayout(header_layout)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("QTabBar::tab { padding: 10px 20px; font-weight: bold; font-size: 14px; }")
        self.tab_grades = QWidget()
        self.tab_timetable = QWidget()
        
        self.tabs.addTab(self.tab_grades, "📊 Bảng Điểm Từng Môn")
        self.tabs.addTab(self.tab_timetable, "📅 Thời Khóa Biểu")
        main_layout.addWidget(self.tabs)

        grades_layout = QVBoxLayout(self.tab_grades)
        
        subject_layout = QHBoxLayout()
        lbl_sub = QLabel("Lựa chọn môn học: ")
        lbl_sub.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.cmb_subject = QComboBox()
        self.cmb_subject.setStyleSheet("padding: 8px; border-radius: 8px; border: 1.5px solid #D1D5DB;")
        self.cmb_subject.addItems(["Python", "Xác suất thống kê", "Toán rời rạc 2", "Tiếng Nhật", "Lý thuyết thông tin"])
        self.cmb_subject.currentIndexChanged.connect(self.update_table)
        self.cmb_subject.currentIndexChanged.connect(self.clear_inputs)
        self.cmb_subject.currentIndexChanged.connect(self.check_teacher_permissions)
        
        subject_layout.addWidget(lbl_sub)
        subject_layout.addWidget(self.cmb_subject)
        subject_layout.addStretch()
        grades_layout.addLayout(subject_layout)

        self.input_frame = QFrame()
        self.input_frame.setObjectName("inputFrame")
        input_layout = QGridLayout(self.input_frame)
        
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("🏷️ Mã Sinh Viên")
        self.txt_name = QLineEdit(); self.txt_name.setPlaceholderText("👤 Họ và Tên")
        
        self.txt_10_1 = QLineEdit(); self.txt_10_1.setPlaceholderText("Điểm 10% (Lần 1)")
        self.txt_10_2 = QLineEdit(); self.txt_10_2.setPlaceholderText("Điểm 10% (Lần 2)")
        self.txt_20 = QLineEdit(); self.txt_20.setPlaceholderText("Điểm 20%")
        self.txt_60 = QLineEdit(); self.txt_60.setPlaceholderText("Điểm 60%")
        self.txt_abs = QLineEdit(); self.txt_abs.setPlaceholderText("Số buổi vắng")
        
        input_layout.addWidget(self.txt_id, 0, 0)
        input_layout.addWidget(self.txt_name, 0, 1, 1, 2)
        
        input_layout.addWidget(self.txt_10_1, 1, 0)
        input_layout.addWidget(self.txt_10_2, 1, 1)
        input_layout.addWidget(self.txt_20, 1, 2)
        input_layout.addWidget(self.txt_60, 1, 3)
        input_layout.addWidget(self.txt_abs, 1, 4)

        grades_layout.addWidget(self.input_frame)

        btn_frame = QFrame()
        btn_layout = QHBoxLayout(btn_frame)
        self.btn_add = QPushButton("➕ Thêm Hồ Sơ (Admin)"); self.btn_add.setObjectName("primaryButton"); self.btn_add.clicked.connect(self.handle_add)
        self.btn_edit = QPushButton("✏️ Cập Nhật Điểm"); self.btn_edit.setObjectName("warningButton"); self.btn_edit.clicked.connect(self.handle_edit)
        self.btn_save = QPushButton("💾 Lưu Sổ Sách"); self.btn_save.setObjectName("successButton"); self.btn_save.clicked.connect(self.handle_save)
        self.btn_del = QPushButton("🗑️ Xóa (Admin)"); self.btn_del.setObjectName("dangerButton"); self.btn_del.clicked.connect(self.handle_delete)
        
        for btn in [self.btn_add, self.btn_edit, self.btn_save, self.btn_del]: btn_layout.addWidget(btn)
        grades_layout.addWidget(btn_frame)

        self.table = QTableWidget(0, 9)
        self.table.setHorizontalHeaderLabels(["Mã SV", "Họ Tên", "10% (1)", "10% (2)", "20%", "60%", "Vắng", "T.Kết (Hệ 10)", "GPA Môn"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.itemClicked.connect(self.load_row_data)
        grades_layout.addWidget(self.table)

        # ================= BẢNG VÀNG DANH DỰ (LUÔN HIỂN THỊ) =================
        self.board_summary = QTextBrowser()
        self.board_summary.setMaximumHeight(200) # Chỉ chiếm 1 góc nhỏ bên dưới
        self.board_summary.setStyleSheet("""
            QTextBrowser {
                background-color: #F8FAFC;
                border: 2px solid #93C5FD;
                border-radius: 8px;
                padding: 10px;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
        """)
        grades_layout.addWidget(self.board_summary)

        # ================= TAB 2: THỜI KHÓA BIỂU =================
        timetable_layout = QVBoxLayout(self.tab_timetable)
        self.btn_save_tkb = QPushButton("💾 Lưu Thời Khóa Biểu")
        self.btn_save_tkb.setObjectName("successButton")
        self.btn_save_tkb.clicked.connect(self.handle_save_timetable)
        timetable_layout.addWidget(self.btn_save_tkb)

        self.tbl_tkb = QTableWidget(13, 7)
        self.tbl_tkb.setHorizontalHeaderLabels(["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ Nhật"])
        self.tbl_tkb.setVerticalHeaderLabels([f"Tiết {i}" for i in range(1, 14)])
        self.tbl_tkb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl_tkb.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.tbl_tkb.setWordWrap(True)
        timetable_layout.addWidget(self.tbl_tkb)

        self.stack.addWidget(self.dash_page)

    def get_current_subject_key(self):
        keys = ['python', 'xstk', 'trr2', 'jp', 'lttt']
        return keys[self.cmb_subject.currentIndex()]

    def clear_inputs(self):
        for txt in [self.txt_10_1, self.txt_10_2, self.txt_20, self.txt_60, self.txt_abs]:
            txt.clear()

    def load_timetable_ui(self):
        self.tbl_tkb.clearContents()
        data = self.manager.timetable_data
        for row in range(13):
            for col in range(7):
                cell_key = f"{row}_{col}"
                text = data.get(cell_key, "")
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignTop | Qt.AlignLeft)
                self.tbl_tkb.setItem(row, col, item)
        self.tbl_tkb.resizeRowsToContents()

    def handle_save_timetable(self):
        data = {}
        for row in range(13):
            for col in range(7):
                item = self.tbl_tkb.item(row, col)
                if item and item.text().strip():
                    data[f"{row}_{col}"] = item.text().strip()
        self.manager.save_timetable(data)
        QMessageBox.information(self, "Thành công", "Đã lưu thời khóa biểu mới cho toàn quân!")

    def open_config_dialog(self):
        dialog = ConfigDialog(self.manager.total_sessions, self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if data:
                self.manager.save_config(data)
                self.update_table()
                QMessageBox.information(self, "Thành công", "Đã cập nhật cấu hình số buổi học!")
            else:
                QMessageBox.warning(self, "Lỗi", "Số buổi phải là số nguyên dương hợp lệ!")

    def handle_login(self):
        user = self.txt_log_user.text().strip()
        pwd = self.txt_log_pass.text().strip()
        success, role_or_msg = self.manager.login(user, pwd)
        if success:
            self.player.stop() 
            self.setup_role_permissions(role_or_msg, user)
            self.update_table()
            self.set_mode(is_login=False) 
            self.stack.setCurrentIndex(2) 
            self.txt_log_pass.clear()
        else:
            QMessageBox.warning(self, "Lỗi", role_or_msg)

    def handle_register(self):
        user = self.txt_reg_user.text().strip()
        pwd = self.txt_reg_pass.text().strip()
        role = self.cmb_role.currentText()
        if not user or not pwd:
            return QMessageBox.warning(self, "Cảnh báo", "Xin chúa công điền đủ thông tin!")
            
        subjects = []
        if role == "teacher":
            subjects = [key for key, chk in self.subject_checkboxes.items() if chk.isChecked()]
            if not subjects:
                return QMessageBox.warning(self, "Cảnh báo", "Giáo đầu phải được phân công ít nhất 1 môn học!")
                
        success, msg = self.manager.register(user, pwd, role, subjects)
        if success:
            QMessageBox.information(self, "Thành công", msg)
            self.txt_reg_user.clear()
            self.txt_reg_pass.clear()
            # Xóa các tick cũ
            for chk in self.subject_checkboxes.values(): chk.setChecked(False)
        else:
            QMessageBox.warning(self, "Lỗi", msg)

    def handle_logout(self):
        self.manager.logout()
        self.player.play() 
        self.set_mode(is_login=True) 
        self.stack.setCurrentIndex(0)

    def setup_role_permissions(self, role, username):
        self.lbl_welcome.setText(f"🎓 Xin chào {role.upper()}: {username}")
        self.load_timetable_ui()
        self.input_frame.setVisible(True)
        self.tbl_tkb.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.btn_save_tkb.setVisible(False)

        inputs = [self.txt_id, self.txt_name, self.txt_10_1, self.txt_10_2, self.txt_20, self.txt_60, self.txt_abs]
        for txt in inputs:
            txt.clear()
            txt.setReadOnly(False)

        self.btn_add.setVisible(False)
        self.btn_edit.setVisible(False)
        self.btn_del.setVisible(False)
        self.btn_config.setVisible(False)
        self.btn_go_create_acc.setVisible(False)
        self.btn_save.setVisible(False) 

        if role == 'admin':
            self.btn_add.setVisible(True)
            self.btn_edit.setVisible(True) 
            self.btn_del.setVisible(True)
            self.btn_config.setVisible(True)
            self.btn_go_create_acc.setVisible(True) 
            self.btn_save.setVisible(True) 
            self.tbl_tkb.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.AnyKeyPressed)
            self.btn_save_tkb.setVisible(True)
                
        elif role == 'teacher':
            self.btn_edit.setVisible(True)
            self.txt_id.setReadOnly(True)
            self.txt_name.setReadOnly(True)
            
        elif role == 'student':
            self.input_frame.setVisible(False)
    def check_teacher_permissions(self):
        if not self.manager.current_user or self.manager.current_user.role != 'teacher': 
            return
            
        curr_sub = self.get_current_subject_key()
        allowed_subjects = self.manager.current_user.subjects

        # Khóa hoặc mở các ô nhập điểm dựa trên việc môn học có nằm trong quyền của giáo viên không
        has_permission = curr_sub in allowed_subjects
        self.btn_edit.setVisible(has_permission)
        
        for txt in [self.txt_10_1, self.txt_10_2, self.txt_20, self.txt_60, self.txt_abs]:
            txt.setReadOnly(not has_permission)
            if not has_permission:
                txt.setPlaceholderText("🔒 Không có quyền")
            else:
                txt.setPlaceholderText("Nhập điểm...")

    def load_row_data(self, item):
        row = item.row()
        student_id = self.table.item(row, 0).text()
        curr_sub = self.get_current_subject_key()
        
        student = next((s for s in self.manager.students if s.student_id == student_id), None)
        if student:
            # 1. Nạp điểm vào khung nhập
            self.txt_id.setText(student.student_id)
            self.txt_name.setText(student.name)
            
            g = student.grades[curr_sub]
            self.txt_10_1.setText(str(g['10_1']))
            self.txt_10_2.setText(str(g['10_2']))
            self.txt_20.setText(str(g['20']))
            self.txt_60.setText(str(g['60']))
            self.txt_abs.setText(str(g['abs']))
            # (Không cần xử lý nhãn nữa vì Bảng Vàng đã hiển thị toàn bộ)

    def update_table(self):
        self.table.setRowCount(0)
        if not self.manager.current_user: return
        
        role = self.manager.current_user.role
        username = self.manager.current_user.username
        curr_sub = self.get_current_subject_key()

        # Biến HTML để xây dựng Bảng Vàng bên dưới
        html = "<h3 style='color: #1E3A8A; margin-top: 0px;'>🏆 TỔNG KẾT GPA🏆</h3>"
        html += "<table width='100%' cellpadding='4' cellspacing='0' style='border-collapse: collapse;'>"

        for s in self.manager.students:
            # Nếu là học sinh, chỉ hiện của mình
            if role == 'student' and s.student_id != username: continue
            
            # --- XỬ LÝ BẢNG ĐIỂM TRÊN ---
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            g = s.grades[curr_sub]
            tk_10 = s.get_subject_gpa_10(curr_sub, self.manager.total_sessions)
            gpa_4 = s.get_subject_gpa_4(curr_sub, self.manager.total_sessions)
            
            total = self.manager.total_sessions.get(curr_sub, 15)
            is_banned = total > 0 and (g['abs'] / total) > 0.2

            data_items = [
                (s.student_id, False), (s.name, False),
                (str(g['10_1']), False), (str(g['10_2']), False),
                (str(g['20']), False), (str(g['60']), False),
                (str(g['abs']), is_banned),
                (f"{tk_10:.1f}" if not is_banned else "0.0 (Cấm)", is_banned),
                (str(gpa_4) if not is_banned else "0.0", is_banned)
            ]

            for col, (text, is_red) in enumerate(data_items):
                item = QTableWidgetItem(text)
                if col == 1: item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                else: item.setTextAlignment(Qt.AlignCenter)
                if is_red:
                    item.setForeground(QColor("red"))
                    font = item.font(); font.setBold(True); item.setFont(font)
                if col >= 7: 
                    font = item.font(); font.setBold(True); item.setFont(font)
                self.table.setItem(row, col, item)

            # --- XỬ LÝ DỮ LIỆU ĐƯA VÀO BẢNG VÀNG BÊN DƯỚI ---
            overall_gpa = s.get_overall_gpa(self.manager.total_sessions)
            classification = s.get_classification(self.manager.total_sessions)
            
            color = "#1E3A8A"
            if overall_gpa >= 3.6: color = "#D97706"     # Vàng cam
            elif overall_gpa >= 3.2: color = "#059669"   # Xanh lá
            elif overall_gpa < 2.5: color = "#DC2626"    # Đỏ
            
            html += f"<tr style='border-bottom: 1px solid #CBD5E1;'>"
            html += f"<td width='40%'><b>👤 {s.name}</b> <i>({s.student_id})</i></td>"
            html += f"<td width='20%'>GPA: <b>{overall_gpa}</b></td>"
            html += f"<td width='40%' style='color: {color}; font-weight: bold;'>{classification}</td>"
            html += "</tr>"

        html += "</table>"
        
        # Cập nhật giao diện Bảng Vàng
        self.board_summary.setHtml(html)

    def handle_add(self):
        sid, name = self.txt_id.text().strip(), self.txt_name.text().strip()
        if not sid or not name: 
            return QMessageBox.warning(self, "Lỗi", "Chúa công hãy điền Mã và Tên sinh viên!")
            
        success, msg = self.manager.add_student(sid, name)
        if success: 
            self.update_table()
            QMessageBox.information(self, "Thành công", msg)
            self.txt_id.clear(); self.txt_name.clear()
        else: 
            QMessageBox.warning(self, "Lỗi", msg)

    def handle_edit(self):
        sid = self.txt_id.text().strip()
        if not sid: return QMessageBox.warning(self, "Lỗi", "Giáo đầu cần chọn sinh viên để nhập điểm!")
        curr_sub = self.get_current_subject_key()
        user = self.manager.current_user
        if user.role == 'teacher' and curr_sub not in user.subjects:
            return QMessageBox.warning(self, "Cảnh báo", "Ngươi không được phép nhúng tay vào môn của giáo đầu khác!")
        try:
            p10_1 = float(self.txt_10_1.text().strip() or 0)
            p10_2 = float(self.txt_10_2.text().strip() or 0)
            p20 = float(self.txt_20.text().strip() or 0)
            p60 = float(self.txt_60.text().strip() or 0)
            ab = int(self.txt_abs.text().strip() or 0)
        except ValueError: 
            return QMessageBox.critical(self, "Lỗi", "Điểm và số buổi vắng phải là con số!")

        success, msg = self.manager.edit_student_subject(sid, curr_sub, p10_1, p10_2, p20, p60, ab)
        if success: 
            self.update_table()
            QMessageBox.information(self, "Thành công", msg)
        else: QMessageBox.warning(self, "Lỗi", msg)

    def handle_save(self):
        self.manager.save_students()
        QMessageBox.information(self, "Thành công", "Đã lưu sổ sách.")

    def handle_delete(self):
        sid = self.txt_id.text().strip()
        if not sid: return QMessageBox.warning(self, "Cảnh báo", "Hãy chọn một người để xóa!")
        reply = QMessageBox.question(self, 'Xác nhận', f"Có chắc muốn trảm {sid}?", 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.manager.delete_student(sid):
                self.txt_id.clear(); self.txt_name.clear(); self.clear_inputs()
                self.update_table()

    def get_base_stylesheet(self):
        return """
            QWidget { font-family: 'Segoe UI'; font-size: 14px; }
            #authFrame { background-color: rgba(255, 255, 255, 220); border-radius: 12px; padding: 20px; max-width: 400px; margin: 0 auto;}
            #inputFrame { background-color: rgba(255, 255, 255, 220); border-radius: 12px; border: 1px solid #E5E7EB; }
            #titleLabel { font-size: 24px; font-weight: 800; color: #1F2937; margin-bottom: 10px; background: transparent; }
            QLineEdit { padding: 10px; border: 1.5px solid #D1D5DB; border-radius: 8px; background: #F9FAFB; }
            QLineEdit:focus { border: 1.5px solid #3B82F6; background: #FFFFFF; }
            QPushButton { padding: 10px 18px; border-radius: 8px; font-weight: bold; color: white; border: none; }
            #primaryButton { background-color: #3B82F6; } #primaryButton:hover { background-color: #2563EB; }
            #successButton { background-color: #10B981; } #successButton:hover { background-color: #059669; }
            #dangerButton { background-color: #EF4444; } #dangerButton:hover { background-color: #DC2626; }
            #warningButton { background-color: #F59E0B; } #warningButton:hover { background-color: #D97706; }
            QTableWidget { background: rgba(255, 255, 255, 220); border-radius: 12px; border: 1px solid #E5E7EB; selection-background-color: #EFF6FF; selection-color: #1E3A8A; outline: none;}
            QHeaderView::section { background: rgba(249, 250, 251, 220); padding: 10px; border: none; border-bottom: 2px solid #E5E7EB; font-weight: bold; font-size: 13px;}
        """

    def get_login_stylesheet(self):
        return """
            #MainWindow {
                border-image: url('meme_ptit.jpg') 0 0 0 0 stretch stretch;
            }
        """ + self.get_base_stylesheet()

    def get_normal_stylesheet(self):
        return """
            #MainWindow {
                background-color: #F0F2F5; 
            }
        """ + self.get_base_stylesheet()