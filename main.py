import sys # Import thư viện hệ thống để xử lý đối số dòng lệnh và lệnh thoát ứng dụng
from PyQt5.QtWidgets import QApplication # Import class QApplication cốt lõi để tạo vòng lặp sự kiện cho GUI
from manager import DataManager # Nạp bộ não quản lý dữ liệu do chúa công định nghĩa
from gui import MainApp # Nạp lớp giao diện chính để hiển thị

if __name__ == "__main__": # Kiểm tra xem mã này có đang được chạy với tư cách là file chính hay không
    app = QApplication(sys.argv) # Khởi tạo một đối tượng ứng dụng PyQt5 với các tham số từ OS
    
    # Khởi tạo quản lý dữ liệu và nạp dữ liệu ban đầu
    manager = DataManager() # Tạo phiên bản của DataManager để kiểm soát bộ nhớ và logic
    manager.load_users() # Đọc danh sách tài khoản quyền hành từ file lưu trữ
    manager.load_students() # Đọc danh sách sinh viên và bảng điểm từ file lưu trữ
    
    # Khởi tạo và hiển thị giao diện
    window = MainApp(manager) # Tạo cửa sổ giao diện chính, bơm "bộ não" manager vào để giao tiếp
    window.show() # Vẽ cửa sổ ứng dụng lên màn hình cho chúa công thao tác
    
    sys.exit(app.exec_()) # Chạy vòng lặp vô tận chờ sự kiện (click, phím...) và đảm bảo tắt tiến trình sạch sẽ khi đóng

# import sys
# from PyQt5.QtWidgets import QApplication
# from manager import DataManager
# from gui import MainApp

# if __name__ == "__main__":
#     app = QApplication(sys.argv)
    
#     # Khởi tạo quản lý dữ liệu và nạp dữ liệu ban đầu
#     manager = DataManager()
#     manager.load_users()
#     manager.load_students()
    
#     # Khởi tạo và hiển thị giao diện
#     window = MainApp(manager)
#     window.show()
    
#     sys.exit(app.exec_())