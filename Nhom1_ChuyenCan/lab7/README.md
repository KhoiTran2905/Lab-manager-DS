# Lab 7 - Client-Centric Consistency Session Proxy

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

**Thuộc chương:** Lecture 07 - Consistency Models ([Slide 37-38](Lect07_consistency_models.pdf))

### Đề bài

**Practical Lab Specifications: Client-Centric Session Proxy**

Lab Assignment Overview:
- Assignment Title: Client-Centric Consistency Session Proxy Simulator.
- Language: Python, Java, or Go.
- System Architecture: Implement a client proxy sitting between client applications and 3 replicated server stores (S1, S2, S3).

Functional Requirements:
1. Proxy tracks client session vectors V_read, V_write.
2. Implement Monotonic Reads and Read-Your-Writes enforcement logic.
3. Simulate network delay/divergence across replicas S1, S2, S3.
4. Verify proxy stalls/fetches write sets when client routes to stale replica.

Grading Rubric: Correct session vector tracking & validation logic (40%), Monotonic Reads & Read-Your-Writes enforcement (30%), Stale replica write-set fetching & recovery (20%), Code documentation & design report (10%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
python lab7/session_proxy.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 7 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 7 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
