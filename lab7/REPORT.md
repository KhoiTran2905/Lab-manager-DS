# Lab 7 – Client-Centric Session Proxy (`lab7/session_proxy.py`)

**Đề (slide 37–38):** viết một proxy nằm giữa client và 3 server S1, S2, S3. Proxy giữ `V_read` và `V_write`, bảo đảm **Monotonic Reads** và **Read-Your-Writes**, và khi client bị đẩy sang server cũ thì proxy phải lấy các write còn thiếu về.

**Hiểu nhanh:**
- Mỗi server có vector clock `(c1, c2, c3)`. `ci` là số write gốc từ Si mà server này đã có.
- `V_write`: những gì client **đã ghi**. Đọc ở server nào thì server đó phải có clock ≥ `V_write`. Đây là **Read-Your-Writes**: tôi phải thấy cái tôi vừa ghi.
- `V_read`: những gì client **đã đọc thấy**. Server phải có clock ≥ `V_read`. Đây là **Monotonic Reads**: dữ liệu không được "lùi về quá khứ".
- Nếu server chưa đủ thì proxy báo `Validation Failed`, lấy các write còn thiếu từ server khác (`missing_writes`) và áp vào server đó, rồi mới cho đọc.

**Cách làm (đơn giản):** 3 server là 3 object trong cùng chương trình. Sự lệch nhau giữa các server được giả lập bằng cách write chỉ nằm ở server nhận nó và không tự lan đi (giống mạng chậm hoặc chưa đồng bộ).

**Kịch bản:**
1. *Read-Your-Writes:* ghi `profile_name='Alice'` vào S1, rồi đọc ở S2 có clock (0,0,0). Proxy lấy W1 từ S1 nên đọc ra `'Alice'`.
2. *Monotonic Reads:* hộp thư ở S1 và S2 có 3 email, S3 có 5 email. Đọc S3 được 5 email; refresh thì bị đẩy sang S2. Proxy lấy write từ S3 về, nên vẫn thấy 5 email chứ không "mất" 2 email.
3. *Xung đột ghi:* S1 ghi `theme='dark'` và S2 ghi `theme='light'` song song. Ba server nhận hai write theo ba thứ tự khác nhau nhưng cùng ra `'light'`.
4. Chạy lại kịch bản 1 và 2 với proxy **tắt kiểm tra** (`enforce=False`) để thấy lỗi xảy ra: đọc ra `None`, và email bị biến mất.

**Kết quả (rút gọn, giống trace mẫu slide 38):**
```
[CLIENT] Write profile_name = 'Alice' -> Sent to Server S1
[S1] Write ACK | Client V_write updated to (1, 0, 0)
[SYSTEM] Routing CLIENT Read(profile_name) to Server S2... S2 Clock = (0, 0, 0)
[PROXY] Validation Failed! S2 Clock (0, 0, 0) < V_write (1, 0, 0) (Read-Your-Writes)
[PROXY] Fetching missing write profile_name='Alice' (S1#1) from S1 -> Applying to S2...
[S2] State Updated to (1, 0, 0)
[S2] Read executed -> Returns 'Alice' | V_read = (1, 0, 0)
[CLIENT] Read-Your-Writes Guarantee Preserved!
```

**Đã sửa sau review:**
- **Lỗi cũ:** khi áp một write lấy từ server khác, code gán thẳng `data[key] = value`. Nếu hai server cùng ghi một key, giá trị cuối phụ thuộc vào **thứ tự áp**, nên các server có thể lệch nhau mãi.
- **Cách sửa:** mỗi write mang thêm nhãn `(Lamport timestamp, server gốc)`. Giá trị của key là write có nhãn **lớn nhất** (last-writer-wins).
  - Write tạo ra sau khi đã thấy write khác thì có nhãn lớn hơn, nên thứ tự nhân quả được giữ.
  - Hai write song song có nhãn bằng nhau thì server ID lớn hơn thắng. Luật này giống nhau ở mọi server nên tất cả hội tụ.
- **Sửa kèm:** write đến sai thứ tự (ví dụ S3#2 tới trước S3#1) trước đây bị bỏ qua. Giờ nó được giữ trong `pending` và áp khi write đứng trước đã tới.

```
[SYSTEM] S1 ghi theme='dark' (nhãn 1, S1) || S2 ghi theme='light' (nhãn 1, S2)
[S1] theme = 'light' | Clock = (1, 1, 0)
[S2] theme = 'light' | Clock = (1, 1, 0)
[S3] theme = 'light' | Clock = (1, 1, 0)
[SYSTEM] S1 ghi tiếp theme='blue' (nhãn 2) -> S2 theme = 'blue'
[SYSTEM] S1 nhận write S3#2 trước S3#1: note = None, đang chờ 1 write -> nhận nốt S3#1: note = 'b'
```

**Hạn chế và điểm cần biết:**
- Chỉ làm 2 trong 4 bảo đảm client-centric (đúng theo đề). Chưa có Monotonic Writes và Writes-Follow-Reads.
- Last-writer-wins **bỏ đi** một trong hai write song song (ở trên là `'dark'`) mà không báo cho ai. Hệ cần giữ cả hai thì phải trả cả hai bản cho ứng dụng tự gộp.
- Proxy hỏi **mọi** server để tìm write thiếu, và `V_read` gộp cả clock của server chứ không chỉ các write liên quan tới key vừa đọc. Cách này an toàn nhưng chặt hơn mức cần thiết.

**Bài tập số (slide 35):**
- (2,0,1) < (3,1,1), nên hai sự kiện có quan hệ nhân quả.
- (2,0,1) và (2,2,0) không cái nào ≤ cái nào, nên chúng song song.
- `V_read = (4,2)`: chỉ replica có clock (5,3) phục vụ được. Replica có clock (4,1) phải chờ.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Theo dõi V_read, V_write | `SessionProxy.read`, `write`, `dominates` |
| Monotonic Reads, Read-Your-Writes | `demo_monotonic_reads`, `demo_read_your_writes` |
| Lấy write còn thiếu | `make_fresh`, `Server.missing_writes`, `apply` |
