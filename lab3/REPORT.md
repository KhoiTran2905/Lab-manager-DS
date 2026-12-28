# Lab 3 – Lamport & Vector Clock
- **Ý chính:** Lamport clock chỉ cho thứ tự toàn phần, còn Vector clock phát hiện được hai sự kiện **song song**.
- **Cách làm:** 3 thread chỉ nói chuyện với nhau qua `queue`. Khi nhận tin: `L = max(L, L_msg) + 1` và `V = max từng phần tử` rồi tăng phần tử của mình.
- **Phát hiện song song:** nếu vector của tin nhận được và vector cục bộ không cái nào ≤ cái nào thì in `CONFLICT`. Ví dụ `[2,0,0] || [0,2,0]`.
- **Lưu ý:** đã đặt `seed` nhưng thứ tự chạy của các thread vẫn do hệ điều hành quyết định, nên mỗi lần chạy kết quả hơi khác nhau (lần chạy lại này có 4 dòng `CONFLICT`). Điều này là bình thường.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Lamport | `Process.tick`, `receive`: `max(L, L_msg) + 1` |
| Vector clock | `receive`: max từng phần tử rồi tăng phần tử của mình |
| Phát hiện song song | `concurrent`, dòng `CONFLICT DETECTED` |
| Đồng bộ thread | mỗi tiến trình một `queue.Queue`, `Barrier` trước khi nhận nốt |
