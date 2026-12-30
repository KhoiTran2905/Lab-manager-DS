# Lab 12 - Distributed File System (NFS / HDFS) Simulator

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

**Thuộc chương:** Lecture 12 - Distributed File Systems ([Slide 38-39](Lect12_distributed_file_systems.pdf))

### Đề bài

**Practical Programming Lab: Distributed File System (NFS/HDFS) Simulator**

Lab Assignment Overview:
- Assignment Title: Distributed File System (NFS / HDFS Protocol) Simulator.
- Language Support: Python, Java, or Go.
- Architecture: Build a socket-based Server process (VFS/Metadata Manager) and 3 Client processes.

Required Technical Features:
1. Implement File Handle generation and VFS lookup table.
2. Implement Close-to-Open consistency caching with `mtime` TTL validation.
3. Implement HDFS 2x Chunk Replication across simulated DataNode storage directories.
4. Log client/server RPC interaction traces to terminal console.

Grading Rubric: NFS File Handle & RPC VFS Lookup Implementation (30%), Close-to-Open Caching & TTL Attribute Validation Logic (30%), HDFS Chunk Slicing & Replication Recovery (25%), Code Quality, Documentation & Design Report (15%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
python lab12/dfs_simulator.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

Chương trình tạo các thư mục DataNode giả lập trong `lab12/datanodes/`.

## Ảnh chụp màn hình

![Lab 12 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 12 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
