# Nhóm 1 - Bài tập Chuyên cần (Group 1 - Attendance Labs)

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
cd Lab-manager-DS/Nhom1_ChuyenCan
```

**Cài đặt:**
- Lab 1: cần Node.js 18 trở lên, chạy `npm install` trong `lab1`.
- Lab 11: `pip install flask`.
- Các lab còn lại: Python 3, không cần thư viện ngoài.

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

| Lab | Slide | Nội dung | Chạy | Báo cáo |
|---|---|---|---|---|
| [lab1](lab1/README.md) | Lect01 – Latency Hiding | Form đăng ký: kiểm tra ở server và ở client, đo chênh lệch | `node lab1/server.js` rồi `node lab1/measure.js` ở cửa sổ khác (cài một lần: `npm install` trong `lab1`) | [README](lab1/README.md#kiến-trúc) |
| [lab2](lab2/README.md) | Lect02 – RPC & Naming | RPC stub / skeleton (marshal JSON qua TCP), registry trên vòng Chord 10 node, tìm dịch vụ theo tên kể cả sau khi nó đổi port | `python lab2/mini_dht.py` | [REPORT](lab2/REPORT.md) |
| [lab3](lab3/README.md) | Lect03 – Logical Clock Simulator | 3 thread giao tiếp qua queue, Lamport + Vector clock, phát hiện sự kiện song song (`\|\|`) | `python lab3/logical_clocks.py` | [REPORT](lab3/REPORT.md) |
| [lab6](lab6/README.md) | Lect06 – Quorum KV Store | Kiểm tra luật Gifford, so sánh tải đọc nhiều / ghi nhiều, chịu lỗi khi bản sao chết | `python lab6/quorum.py` | [REPORT](lab6/REPORT.md) |
| [lab7](lab7/README.md) | Lect07 – Session Proxy | Proxy giữ V_read / V_write, bảo đảm Monotonic Reads và Read-Your-Writes trên 3 server S1–S3 bị lệch nhau; xung đột ghi giải quyết bằng nhãn Lamport | `python lab7/session_proxy.py` | [REPORT](lab7/REPORT.md) |
| [lab11](lab11/README.md) | Lect11 – RESTful Order Service & OpenAPI | Flask REST API `/api/v1/orders`, status code chuẩn, JWT Bearer, HATEOAS `_links`, file `openapi.yaml` | `python lab11/client_demo.py` (tự bật server và gọi thử) | [REPORT](lab11/REPORT.md) |
| [lab12](lab12/README.md) | Lect12 – DFS (NFS / HDFS) Simulator | 1 server + 3 client qua TCP: File Handle + VFS, cache Close-to-Open với TTL và mtime, chunk nhân bản 2x trên 3 thư mục DataNode | `python lab12/dfs_simulator.py` (~6 giây) | [REPORT](lab12/REPORT.md) |

## Những phần đã lược bớt so với đề gốc
- Lab 2: dựng finger table trực tiếp từ danh sách node, không có giao thức join/stabilize; dùng socket, không dùng MPI.
- Lab 10, 12: các bên chạy trong 1 chương trình (mỗi thread có một socket riêng), cho dễ chạy và dễ xem log. Lab 4, 5, 8, 9 dùng process riêng của hệ điều hành.
- Lab 6: bản sao là object trong bộ nhớ, không qua mạng (lab 8 làm quorum trên socket).
- Lab 7: 3 server là object trong cùng chương trình (đề không bắt buộc socket). Độ trễ mạng được giả lập bằng việc write chưa lan sang server khác.
- Lab 11: lưu trong bộ nhớ, không có CSDL. Không có Swagger UI; hợp đồng là file `openapi.yaml` viết tay.
- Lab 12: `WRITE` thay cả file, không ghi theo offset. Không có khóa file (NFSv4), không có Rack Awareness, NameNode không ghi edit log.
