# Lab 5 - Two-Phase Commit (2PC) Simulator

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

**Thuộc chương:** Lecture 05 - Transactions and Fault Tolerance ([slide 53-54](Lect05_transactions_and_fault_tolerance.pdf))

### Đề bài

**Practical Programming Lab: 2PC Simulator**

```python
# 2PC Coordinator Pseudocode
def execute_2pc_transaction(tx_id, participants):
    log.append(f'START_2PC {tx_id}')
    votes = multicast('VOTE_REQUEST', participants)
    if all(v == 'VOTE_COMMIT' for v in votes.values()):
        log.append(f'GLOBAL_COMMIT {tx_id}')
        multicast('GLOBAL_COMMIT', participants)
    else:
        log.append(f'GLOBAL_ABORT {tx_id}')
        multicast('GLOBAL_ABORT', participants)
```

Key Implementation Details:
- Language: Python, Java, or Go.
- Architecture: 1 Coordinator socket server + 3 Participant socket servers.
- Stable Storage: Synchronously append state changes to local WAL log files.
- Failure Injection: Simulate a Participant voting ABORT and reboot log recovery.

Grading Rubric: 2PC Protocol & State Machines 40%, Stable Storage Write-Ahead Logging 30%, Failure Injection & Log Recovery Test 20%, Design Report & Documentation 10%.

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11). Không cần thư viện ngoài.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom2_GiuaKy
python lab5/two_phase_commit.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

Mỗi lần chạy sẽ xóa và ghi lại các file WAL trong `lab5/logs/`.

## Ảnh chụp màn hình

![Lab 5 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 5 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
