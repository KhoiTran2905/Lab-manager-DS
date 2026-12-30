# Lab 4 - Distributed Leader Election

## (A) Thông tin chung

| | |
|---|---|
| **Trường** | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Học phần** | INT1405 - Hệ thống Phân tán |
| **Sinh viên** | Trần Minh Khôi |
| **Mã sinh viên** | N23DCCN168 |
| **Email trường cấp** | n23dccn168@student.ptithcm.edu.vn |

## (B) Mô tả bài tập

**Nhóm:** Nhóm 2 - Bài tập Giữa kỳ (Group 2 - Midterm Exam Labs)

**Thuộc chương:** Lecture 04 - Processes and Coordination ([slide 36-37](Lect04_processes_and_coordination.pdf))

### Đề bài

**Practical Programming Lab: Distributed Leader Election**

Simulator Specifications:
- Multi-Threaded Architecture: Spawn 5 process instances P1 … P5 communicating over sockets.
- Protocol Implementation: Implement Bully Algorithm OR Ring Election Protocol.
- Fault Injection: Simulate coordinator crash by terminating active leader thread P5.
- Verification: Confirm remaining nodes detect timeout and elect new leader P4.

Lab Deliverables:
- Executable Source Code (Python, Java, or Go).
- Console Trace Output Log showing election message sequences.
- 2-Page Architectural Design Report.

Grading Rubric: Election Protocol Logic 40%, Automated Failure Detection 30%, Execution Trace Output 20%, Design Report 10%.

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
python lab4/bully_election.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 4 - kết quả chạy, phần 1](screenshots/run-1.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
