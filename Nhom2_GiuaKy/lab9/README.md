# Lab 9 - Secure RPC & KDC Authentication Proxy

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

**Thuộc chương:** Lecture 09 - Security Concepts ([Slide 39-40](lect09_security_concepts.pdf))

### Đề bài

**Practical Programming Lab: Secure RPC Proxy Simulator**

Lab Overview & Assignment Goals:
- Assignment Title: Secure RPC & KDC Authentication Proxy Simulator.
- Language: Python, Java, or Go.
- Architecture: Implement 3 socket processes: KDC Daemon, Client App, and Secure Resource Server.

Required Implementation Features:
1. KDC Authentication: Implement Needham-Schroeder ticket granting sequence.
2. Secure RPC Channel: Encrypt RPC payloads using AES-CBC with session key K_AB.
3. Integrity Verification: Attach HMAC-SHA256 checksums to all RPC messages.
4. Anti-Replay Protection: Enforce nonce verification to detect and reject replayed RPC packets.

Grading Rubric: KDC Handshake & Ticket Generation (35%), AES Encryption & HMAC Channel Security (30%), Nonce Replay Mitigation (25%), Documentation & Code Structure (10%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11).

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
pip install cryptography
python lab9/secure_rpc.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 9 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 9 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
