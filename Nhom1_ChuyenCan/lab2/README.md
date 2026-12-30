# Lab 2 - Mini-DHT Registry & Messaging Client

## (A) Thông tin chung

| | |
|---|---|
| **Trường** | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Học phần** | INT1405 - Hệ thống Phân tán |
| **Sinh viên** | Trần Minh Khôi |
| **Mã sinh viên** | N23DCCN168 |
| **Email trường cấp** | n23dccn168@student.ptithcm.edu.vn |

## (B) Mô tả bài tập

**Nhóm:** Nhóm 1 - Bài tập Chuyên cần (Group 1 - Attendance Labs)

**Thuộc chương:** Lecture 02 - Distributed Communication and Naming ([slide 38](Lect02_Distributed_Communication_and_Naming.pdf))

### Đề bài

**Synthesis & Practical Assignment - Lab Briefing**

- **Task:** Implement a mini-DHT registry and messaging client.
- **Step 1:** Use Sockets/MPI to establish node communication.
- **Step 2:** Build an O(log N) finger table for flat name resolution.
- **Deliverable:** A fault-tolerant system where a client can discover and message a node even if its IP address changes.

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
python lab2/mini_dht.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 2 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 2 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
