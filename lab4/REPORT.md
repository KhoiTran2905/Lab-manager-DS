# Lab 4 – Báo cáo thiết kế: Bầu leader bằng thuật toán Bully

Chạy: `python lab4/bully_election.py`

## 1. Bài toán
Năm tiến trình P1..P5 cần đúng một leader. Khi leader chết, các tiến trình còn sống phải tự phát hiện và thống nhất leader mới. Bully chọn **tiến trình còn sống có ID lớn nhất**.

Giả định của thuật toán: mọi tiến trình biết ID của nhau, tiến trình lỗi thì dừng hẳn (crash), và thời gian truyền tin có giới hạn nên timeout là dấu hiệu tin được.

## 2. Kiến trúc
Mỗi tiến trình là một thread có UDP socket riêng ở port `9300 + ID`. Chúng không đọc trạng thái của nhau, chỉ gửi tin nhắn.

| Tin nhắn | Ai gửi | Ý nghĩa |
|---|---|---|
| `HEARTBEAT` | leader → tất cả, mỗi 0,3 s | "Tôi còn sống" |
| `ELECTION` | người phát hiện → mọi ID lớn hơn | "Có ai lớn hơn tôi còn sống không?" |
| `OK` | ID lớn hơn → người hỏi | "Có, để tôi lo" |
| `COORDINATOR` | người thắng → tất cả | "Tôi là leader mới" |

```
             1 s không có HEARTBEAT, hoặc nhận ELECTION
  FOLLOWER ---------------------------------------------> ELECTION (gửi ELECTION, chờ 0,5 s)
     ^                                                      |                  |
     |            nhận OK: chờ COORDINATOR                  |                  | hết giờ, không ai OK
     +------------------------------------------------------+                  v
     |                                                                      LEADER
     +<---- nhận COORDINATOR ------------------------------- gửi COORDINATOR, rồi HEARTBEAT định kỳ
```

Nếu đã nhận `OK` mà quá 1 s vẫn không có heartbeat hay `COORDINATOR`, tiến trình bầu lại từ đầu.

## 3. Kịch bản lỗi
Sau 1,5 s, P5 bị tắt.
```
[P2] Timeout detected! Leader P5 không phản hồi. Initiating Election...
[P2] Send ELECTION -> P3, P4, P5
[P3] Recv ELECTION from P2 -> Reply OK
[P4] Recv ELECTION from P2 -> Reply OK
[P3] Send ELECTION -> P4, P5
[P4] Send ELECTION -> P5
[P4] Recv ELECTION from P3 -> Reply OK
[P4] Timeout waiting for higher nodes -> NEW LEADER!
[P4] Broadcast COORDINATOR to P1, P2, P3, P5
```
Để trace luôn bắt đầu từ P2 như đề, `main` cố tình cho P1, P3, P4 phát hiện lỗi muộn hơn. Bỏ đoạn đó thì ai phát hiện trước cũng được, P4 vẫn thắng.

## 4. Độ phức tạp thông điệp
Xét N tiến trình, chỉ leader N chết, mỗi tiến trình khởi động bầu cử một lần:

| Trường hợp | ELECTION | OK | COORDINATOR | Tổng | N = 5 |
|---|---|---|---|---|---|
| Tốt nhất: P(N−1) phát hiện | 1 | 0 | N−1 | N | 5 |
| Trace ở mục 3: chỉ P2 phát hiện | 3+2+1 = 6 | 2+1 = 3 | 4 | – | 13 |
| Xấu nhất: P1 phát hiện | N(N−1)/2 | (N−1)(N−2)/2 | N−1 | N(N−1) | 20 |

- Xấu nhất là **O(N²)**, tốt nhất là **O(N)**.
- Thực tế có thể nhiều hơn công thức. Tiến trình nhận `OK` là xong lượt bầu ngay, nên một `ELECTION` tới sau làm nó gửi thêm một vòng; P1 và P3 cũng có thể tự phát hiện lỗi cùng lúc với P2. Một lần đo như vậy tốn 28 tin (15 `ELECTION`, 9 `OK`, 4 `COORDINATOR`), và P4 vẫn thắng.
- Heartbeat tốn thêm N−1 tin mỗi 0,3 s khi hệ thống bình thường.
- Thời gian có leader mới: khoảng 1 s phát hiện + 0,5 s chờ `OK` ≈ 1,5 s.

**So với thuật toán Ring:** Ring luôn tốn O(N) tin cho mỗi lượt bầu, nhưng tin phải đi tuần tự hết vòng nên chậm hơn và phải biết bỏ qua nút chết. Với N = 5, Bully nhanh hơn và chi phí O(N²) không đáng kể.

## 5. Trường hợp biên
| Tình huống | Hệ thống xử lý thế nào |
|---|---|
| Nhiều tiến trình cùng phát hiện lỗi | Nhiều cuộc bầu chạy song song, nhưng ID lớn nhất còn sống vẫn thắng |
| Người trả `OK` chết trước khi thành leader | Người chờ hết 1 s không nghe gì thì bầu lại |
| Leader chỉ chậm chứ chưa chết | Có thể bị bầu lại oan. Leader vẫn sống sẽ nhận `ELECTION`, trả `OK` và thắng lại |
| Gửi UDP tới tiến trình đã chết | Windows báo `ConnectionResetError`, code bỏ qua |
| Mất gói `OK` | Tiến trình ID nhỏ có thể tự nhận làm leader trong chốc lát, tới khi ID lớn hơn phát `COORDINATOR` |

## 6. Hạn chế
- **Mất gói `COORDINATOR`:** người không nhận được vẫn ghi leader cũ. Heartbeat của leader mới giữ họ không bầu lại nhưng không cập nhật tên leader. Demo chạy trên localhost nên gần như không gặp.
- **Mạng bị chia đôi:** mỗi nửa bầu một leader (split-brain). Muốn tránh phải yêu cầu đa số phiếu như Raft.
- **P5 quay lại:** demo chưa có kịch bản này. Theo Bully, P5 sẽ bầu lại và giành quyền leader.
- `in_election` không có khóa, nên hiếm khi có hai lượt bầu trùng nhau trong một tiến trình. Kết quả cuối không đổi.
- Năm "tiến trình" là thread trong một chương trình, đúng gợi ý "Multi-threaded Sockets" của đề.
