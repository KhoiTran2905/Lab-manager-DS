# Lab 3 – Lamport & Vector Clock
- **Ý chính:** Lamport clock chỉ cho thứ tự toàn phần, còn Vector clock phát hiện được hai sự kiện **song song**.
- **Cách làm:** 3 thread chỉ nói chuyện với nhau qua `queue`. Khi nhận tin: `L = max(L, L_msg) + 1` và `V = max từng phần tử` rồi tăng phần tử của mình.
- **Phát hiện song song:** nếu vector của tin nhận được và vector cục bộ không cái nào ≤ cái nào thì in `CONFLICT`. Ví dụ `[2,0,0] || [0,2,0]`.
- **Lưu ý:** đã đặt `seed` nhưng thứ tự chạy của các thread vẫn do hệ điều hành quyết định, nên mỗi lần chạy kết quả hơi khác nhau (lần chạy lại này có 4 dòng `CONFLICT`). Điều này là bình thường.

**Sơ đồ kiến trúc thread:**

```
   +-------------------+   +-------------------+   +-------------------+
   | inboxes[0] (Queue)|   | inboxes[1] (Queue)|   | inboxes[2] (Queue)|
   +---------+---------+   +---------+---------+   +---------+---------+
             | get                   | get                   | get
             v                       v                       v
   +-------------------+   +-------------------+   +-------------------+
   |     Thread P0     |   |     Thread P1     |   |     Thread P2     |
   | LOCAL/SEND/RECV   |   | LOCAL/SEND/RECV   |   | LOCAL/SEND/RECV   |
   | Lamport: L0       |   | Lamport: L1       |   | Lamport: L2       |
   | Vector: [_, _, _] |   | Vector: [_, _, _] |   | Vector: [_, _, _] |
   +---------+---------+   +---------+---------+   +---------+---------+
             | put                   | put                   | put
             v                       v                       v
      inboxes[1], [2]         inboxes[0], [2]         inboxes[0], [1]

   Tin nhắn = (ID người gửi, Lamport, bản sao Vector)
```

Đầu ra của tiến trình này là hàng đợi đầu vào của tiến trình kia. Hai đồng hồ là biến riêng của từng thread, không thread nào đọc đồng hồ của thread khác.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Lamport | `Process.tick`, `receive`: `max(L, L_msg) + 1` |
| Vector clock | `receive`: max từng phần tử rồi tăng phần tử của mình |
| Phát hiện song song | `concurrent`, dòng `CONFLICT DETECTED` |
| Đồng bộ thread | mỗi tiến trình một `queue.Queue`, `Barrier` trước khi nhận nốt |
