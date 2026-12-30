# Nhóm 2 - Bài tập Giữa kỳ (Group 2 - Midterm Exam Labs)

## (A) Thông tin chung

| | |
|---|---|
| **Trường** | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Học phần** | INT1405 - Hệ thống Phân tán |
| **Sinh viên** | Trần Minh Khôi |
| **Mã sinh viên** | N23DCCN168 |
| **Email trường cấp** | n23dccn168@student.ptithcm.edu.vn |

## (B) Danh sách bài tập của nhóm

Bấm vào tên lab để xem **đề bài đầy đủ, cách cài đặt, cách chạy và ảnh chụp màn hình**.

Lab 11 thuộc cả hai nhóm nên có mặt ở cả hai thư mục, nội dung giống nhau.

**Tải về** (các lệnh trong bảng chạy từ thư mục nhóm này):

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
```

**Cài đặt:**
- Lab 9, 10: `pip install cryptography`.
- Lab 11: `pip install flask`.
- Các lab còn lại: Python 3, không cần thư viện ngoài.

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

| Lab | Slide | Nội dung | Chạy | Báo cáo |
|---|---|---|---|---|
| [lab4](lab4/README.md) | Lect04 – Leader Election | Thuật toán Bully, 5 process dùng UDP socket, heartbeat, kill leader P5 → bầu được P4 | `python lab4/bully_election.py` | [REPORT](lab4/REPORT.md) |
| [lab5](lab5/README.md) | Lect05 – 2PC Simulator | 1 Coordinator + 3 Participant trên TCP, ghi WAL ra `lab5/logs/`; Tx 101 bị abort vì P3 xung đột khóa; Tx 102 có P2 crash rồi khôi phục từ WAL; Tx 103 có P2 bị block vì chưa có quyết định | `python lab5/two_phase_commit.py` | [REPORT](lab5/REPORT.md) |
| [lab8](lab8/README.md) | Lect08 – Gossip & Quorum | 5 replica TCP, quorum Gifford (NR, NW), gossip Push-Pull mỗi 2s, xóa bằng Tombstone, ghi trùng version phân thắng thua bằng ID client | `python lab8/gossip_quorum.py` (~10 giây) | [REPORT](lab8/REPORT.md) |
| [lab9](lab9/README.md) | Lect09 – Secure RPC & KDC | KDC + Alice + Bob qua TCP: Needham-Schroeder, AES-CBC, HMAC-SHA256, chống replay bằng nonce ở cả request và response | `python lab9/secure_rpc.py` | [REPORT](lab9/REPORT.md) |
| [lab10](lab10/README.md) | Lect10 – Secure Group Multicast & ABAC | Key Server giữ cây khóa LKH (N=8), đổi khóa khi Join / Leave, multicast mã hóa AES-256-GCM, ABAC kiểm tra Role + Time | `python lab10/secure_group.py` | [REPORT](lab10/REPORT.md) |
| [lab11](lab11/README.md) | Lect11 – RESTful Order Service & OpenAPI | Flask REST API `/api/v1/orders`, status code chuẩn, JWT Bearer, HATEOAS `_links`, file `openapi.yaml` | `python lab11/client_demo.py` (tự bật server và gọi thử) | [REPORT](lab11/REPORT.md) |

## Những phần đã lược bớt so với đề gốc
- Lab 10, 12: các bên chạy trong 1 chương trình (mỗi thread có một socket riêng), cho dễ chạy và dễ xem log. Lab 4, 5, 8, 9 dùng process riêng của hệ điều hành.
- Lab 8: gossip gửi toàn bộ dữ liệu mỗi lần (không dùng digest hay Merkle tree), đủ dùng cho dữ liệu nhỏ.
- Lab 9: chưa có Denning-Sacco (timestamp trong Ticket) và chưa có thời hạn cho Ticket.
- Lab 10: cây có sức chứa cố định 8 lá, không tự lớn thêm. Multicast giả lập bằng TCP gửi cho mọi kết nối, không dùng IP multicast thật. Khóa riêng của client coi như đã đăng ký sẵn với Key Server.
- Lab 11: lưu trong bộ nhớ, không có CSDL. Không có Swagger UI; hợp đồng là file `openapi.yaml` viết tay.
