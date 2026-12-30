# Lab 8 - Distributed Gossip & Quorum Simulator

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

**Thuộc chương:** Lecture 08 - Consistency Protocols and Quorum Systems ([Slide 36-38](Lect08_consistency_protocols%20and%20quorum_systems.pdf))

### Đề bài

**Practical Lab Assignment: Distributed Gossip & Quorum Simulator**

Lab Overview & Assignment Goals:
- Assignment: Distributed Gossip Protocol & Quorum Key-Value Store Simulator.
- Language: Python, Java, or Go.
- Architecture: Spawn 5 replica server processes (S1..S5) communicating via TCP/UDP sockets.

Required Features:
1. Implement Gifford's Quorum voting (configurable NR, NW).
2. Implement Push-Pull Anti-Entropy gossip synchronization between replicas.
3. Implement Death Certificates (Tombstones) for deleted key-value entries.

Socket & State Specifications:
- Key-Value Memory Structure: `key -> {value, version_number, is_tombstone}`.
- Periodic Gossip Thread: Every 2 seconds, each replica picks a random peer socket and initiates Push-Pull anti-entropy exchange.

Quorum Query Protocol:
- Client proxy sends read/write queries with specified NR and NW thresholds.
- Read quorums inspect version numbers across responding replicas and return the object with the highest version.

Grading Rubric: Gifford Quorum Voting Implementation (35%), Anti-Entropy Sync Logic (30%), Tombstone Handling (25%), Documentation (10%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
python lab8/gossip_quorum.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 8 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 8 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
