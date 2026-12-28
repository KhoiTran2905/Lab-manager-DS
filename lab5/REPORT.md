# Lab 5 – Báo cáo thiết kế: Two-Phase Commit (2PC)

Chạy: `python lab5/two_phase_commit.py` (WAL ghi ra `lab5/logs/`)

## 1. Mục tiêu
Một giao dịch chạy trên 3 participant phải **cùng commit hoặc cùng abort**, kể cả khi có máy chết giữa chừng.

## 2. Giao thức
Coordinator (port 9400) và P1–P3 (port 9401–9403) là các TCP server. Mỗi participant là **một process riêng**: crash là process thoát ngay bằng `os._exit`, reboot là mở process mới, chỉ còn lại file WAL trên đĩa.
```
COORDINATOR                                   PARTICIPANT
log START_2PC
  ---------------- VOTE_REQUEST ------------>  khóa bận?  -> log VOTE_ABORT
  <--------- VOTE_COMMIT / VOTE_ABORT -------  không bận  -> log VOTE_COMMIT (READY)
log GLOBAL_COMMIT (mọi phiếu đều COMMIT)
 hoặc GLOBAL_ABORT (có phiếu ABORT / không trả lời)
  --------- GLOBAL_COMMIT / GLOBAL_ABORT --->  log quyết định, commit hoặc rollback
  <------------------- ACK ------------------
```
| Trạng thái participant | Được tự quyết không? |
|---|---|
| Chưa vote | Được, có thể abort |
| READY (đã `VOTE_COMMIT`) | **Không.** Phải biết quyết định của coordinator |
| Đã có `GLOBAL_*` | Đã xong |

## 3. Write-Ahead Log
Mỗi bản ghi được `flush` và `fsync` xuống đĩa **trước khi** gửi tin. Nhờ vậy lời hứa đã gửi đi không bao giờ bị quên sau khi crash. Quyết định của coordinator có hiệu lực từ lúc `GLOBAL_COMMIT` nằm trong WAL.

## 4. Kịch bản lỗi
| Tx | Lỗi | Kết quả |
|---|---|---|
| 101 | P3 xung đột khóa | P3 `VOTE_ABORT`, cả nhóm abort |
| 102 | P2 crash sau khi vote | P1, P3 commit. P2 bật lại, đọc WAL thấy READY, hỏi coordinator rồi commit |
| 103 | P2 crash và bật lại khi coordinator **còn đang thu phiếu** | P2 bị **BLOCKED**, chờ có quyết định rồi commit theo |

Cuối chương trình tự kiểm tra: mỗi giao dịch có đúng một kết quả, giống nhau ở cả 4 WAL.

## 5. Khôi phục
Participant bật lại sẽ đọc WAL:
- có `GLOBAL_*`: giao dịch đã xong;
- chỉ có `VOTE_COMMIT`: hỏi coordinator, lặp lại tới khi có câu trả lời.

Coordinator trả lời theo ba trường hợp:
- có quyết định trong WAL: trả quyết định đó;
- **còn đang thu phiếu: trả "chưa có"**, participant phải chờ;
- không còn dấu vết gì: trả `GLOBAL_ABORT` (presumed abort).

Trường hợp giữa rất quan trọng. Nếu trả `GLOBAL_ABORT` khi còn đang thu phiếu, coordinator có thể commit ngay sau đó, và P2 abort trong khi P1, P3 commit. Bản trước của lab mắc đúng lỗi này; Tx 103 là kịch bản kiểm tra lại.

## 6. Giới hạn blocking của 2PC
- Participant ở READY **không thể tự quyết**: abort thì có thể bên khác đã commit, commit thì có thể bên khác đã abort.
- Coordinator chết sau khi thu phiếu thì mọi participant READY bị kẹt, và **giữ khóa** suốt thời gian đó. Giao dịch khác cần cùng dữ liệu cũng phải chờ.
- Hỏi participant khác chỉ giúp khi có người đã biết quyết định hoặc chưa vote. Nếu tất cả đều READY thì vẫn kẹt.
- Cách khắc phục: **3PC** thêm pha pre-commit (chỉ đúng khi mạng không bị chia cắt), hoặc nhân bản coordinator bằng Paxos / Raft.

## 7. Hạn chế của bản mô phỏng
- Chưa có kịch bản coordinator crash. Participant sẽ chờ mãi, đúng bản chất 2PC, nhưng coordinator chưa có hàm khôi phục từ WAL.
- Khóa chỉ là một danh sách đặt sẵn để tạo xung đột; participant chưa thật sự giữ khóa khi READY.
- `commit` và `rollback` chỉ ghi log, không có dữ liệu thật.
- Coordinator chạy trong process chính, cùng với kịch bản demo.
