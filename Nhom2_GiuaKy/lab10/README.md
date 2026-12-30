# Lab 10 - Secure Group Multicast & ABAC Policy Simulator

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

**Thuộc chương:** Lecture 10 - Security Mechanisms ([Slide 36-40](lect10_security_mechanisms.pdf))

### Đề bài

**Practical Lab: Secure Group Multicast & Access Control Simulator**

Assignment Title & Objectives:
- Title: Secure Group Multicast & ABAC Policy Simulator.
- Language: Python, Java, or Go.
- Goal: Implement a Key Graph Controller managing dynamic group membership rekeying and ABAC policy evaluation.

Key System Requirements:
1. Implement LKH Binary Key Tree for dynamic group rekeying (Join/Leave).
2. Encrypt multicast payloads using AES-256-GCM with root group key.
3. Implement ABAC Policy Engine verifying Subject, Action, and Time attributes.
4. Log console traces showing O(log N) rekey message exchanges.

Server Architecture:
- Key Server process hosts LKH Binary Tree in memory.
- Tracks Member IDs, Leaf Positions, and Node KEKs.
- Exposes Socket API for Member Join, Leave, and Multicast Message Dispatch.

Client Node Architecture:
- Group Client process connects via TCP socket.
- Stores local key array (Leaf Key + Path KEKs + Root Group Key).
- Listens for multicast rekey messages and updates local key holdings dynamically.

LKH Rekey Message Format:
- Header: MSG_TYPE (JOIN/LEAVE), REKEY_NODE_ID.
- Payload: Encrypted array of {Node_ID, New_KEK} blocks encrypted under child keys.
- Clients parse message, locate block matching held child key, and decrypt new path KEKs.

ABAC Policy Engine Integration:
- Policy Engine checks client attributes before dispatching multicast message.
- Rule: ALLOW IF Client.Role == 'Publisher' AND Time >= 08:00 AND Time <= 18:00.

Verification Checklist:
- Verify departing members cannot decrypt new multicast messages.
- Verify new joining members cannot decrypt past recorded messages.

Grading Rubric: LKH Binary Tree & Rekeying Logic (35%), AES Multicast Encryption & Decryption (30%), ABAC Policy Engine Evaluation (25%), Code Structure & Design Report (10%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11).

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
pip install cryptography
python lab10/secure_group.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

## Ảnh chụp màn hình

![Lab 10 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 10 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
