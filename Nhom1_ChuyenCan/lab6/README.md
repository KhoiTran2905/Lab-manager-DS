# Lab 6 - Quorum-Based Key-Value Store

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

**Thuộc chương:** Lecture 06 - Consistency and Replication (phần Quorum Systems (Module 4))

### Đề bài

**Quorum-Based Key-Value Store (Gifford's voting)**

(Slide Lecture 06 không có trang đề riêng; dưới đây là yêu cầu mà bài này thực hiện, dựa trên phần Quorum Systems của bài giảng.)

- Xây kho key-value nhân bản trên N = 5 bản sao, NR và NW cấu hình được; mỗi giá trị có version.
- Kiểm tra hai luật Gifford: `NR + NW > N` và `NW > N/2`; từ chối cấu hình sai luật.
- So sánh chi phí của các cấu hình với tải đọc nhiều và tải ghi nhiều.
- Mô phỏng bản sao bị chết để xem khả năng chịu lỗi khi đọc và ghi.
- Cho thấy hậu quả (đọc dữ liệu cũ, trùng version) khi vi phạm từng luật.

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
python lab6/quorum.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 6 - kết quả chạy, phần 1](screenshots/run-1.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
