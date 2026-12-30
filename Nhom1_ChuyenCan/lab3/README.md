# Lab 3 - Logical Clock Simulator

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

**Thuộc chương:** Lecture 03 - Time & Synchronization ([slide 52-54](Lect03_time_and_synchronization.pdf))

### Đề bài

**Programming Lab - Logical Clock Simulator**

Lab Objectives & Setup:
- Programming Language: Python 3, Java, or Go.
- Architecture: Implement 3 concurrent thread processes (P_A, P_B, P_C) communicating via thread-safe queues.
- Clock Data Structures: (1) scalar integer counter for Lamport clocks; (2) integer array of size 3 for Vector clocks.

Simulator Event Loop Requirements:
- Random Event Generator: each thread randomly executes:
  1. Internal local compute event (increments local clock).
  2. Message send event (piggybacks vector timestamp, pushes to target queue).
  3. Message receive event (pops queue, performs component-wise max merge).
- Concurrency Detection: automated log when received vector clock is concurrently conflict with local vector clock.

Implementation Requirements:
- Specification: Thread architecture diagram showing 3 worker threads with input/output queue pipes and internal clock state registers.
- Thread synchronization MUST use message-passing queues rather than shared global memory variables to reflect distributed systems constraints.

Grading Rubric: Lamport Clock Update Mechanics (25%), Vector Clock Merge Logic (35%), Concurrency Conflict Detection (20%), Code Quality & Logging Transparency (20%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
python lab3/logical_clocks.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 3 - kết quả chạy, phần 1](screenshots/run-1.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
