# Lab 8 – Gossip & Quorum Key-Value Store (`lab8/gossip_quorum.py`)

**Đề (slide 36–38):** 5 replica S1..S5 nói chuyện qua socket.
1. Quorum Gifford với NR, NW cấu hình được.
2. Gossip Push-Pull Anti-Entropy mỗi 2 giây.
3. Tombstone cho việc xóa.

Dữ liệu lưu dạng `key -> {value, version, writer, is_tombstone}`.

**Cách làm:**
- Mỗi replica là một process riêng chạy TCP server ở port 9501–9505, cộng thêm một thread gossip.
- **Ghi (NW=3):**
  1. Client hỏi version hiện tại trên NW replica.
  2. Version mới = lớn nhất + 1.
  3. Ghi vào NW replica đó.
  - Vì NW > N/2 nên luôn thấy version mới nhất.
- **Đọc (NR=3):** hỏi NR replica và lấy bản có version cao nhất. Nếu bản đó là tombstone thì coi như "không có".
- **Gossip Push-Pull:**
  1. Mỗi khoảng 2s, replica chọn ngẫu nhiên một peer.
  2. Replica gửi **toàn bộ** dữ liệu của mình (push) và nhận lại dữ liệu của peer (pull).
  3. Với từng key, bên nào có version lớn hơn thì thắng.
- **Tombstone:** xóa = ghi `{value: None, version: v+1, is_tombstone: True}`. Bản xóa này có version cao hơn nên lan đi được bằng gossip giống một write bình thường.

**Kịch bản và kết quả:**
1. Ghi `user1='Bob'` vào S1–S3 (lúc này gossip đang tắt), nên S4 và S5 còn cũ. Đọc từ **S3, S4, S5** vẫn ra `'Bob'`, vì quorum đọc chắc chắn chạm ít nhất một replica mới (ở đây là S3), đúng như luật `NR + NW > N`.
2. Bật gossip: sau khoảng 2s cả 5 replica có `'Bob' (Ver 1)`.
3. Xóa `user1` thì thành tombstone Ver 2. Gossip lan đi, và cả 5 node đều có `TOMBSTONE (Ver 2)`.
4. **So sánh:** xóa *thật* `user2` trên S1–S3 (không dùng tombstone). Khi gossip, S4 và S5 tưởng S1–S3 "chưa nhận" `user2` nên gửi lại, và `'Carol'` **sống lại** trên cả 5 node. Đây chính là lý do phải có Death Certificate.
5. **Hai client ghi cùng lúc:** client 1 ghi `'Dave'` vào S1–S3, client 2 ghi `'Erin'` vào S3–S5, cả hai đều tính ra Ver 1. Sau gossip, cả 5 replica đều là `'Erin'`.

**Đã sửa sau review:**
- **Lỗi cũ:** client đọc version rồi mới ghi, giữa hai bước không có khóa, nên hai client ghi cùng lúc có thể ra **cùng version với hai giá trị khác nhau**. `merge` chỉ đổi khi version lớn hơn hẳn, nên hai giá trị đó tồn tại mãi và gossip không làm chúng hội tụ.
- **Cách sửa:** mỗi bản ghi mang thêm `writer` (ID của client). Bản mới hơn là bản có `(version, writer)` lớn hơn (hàm `rank`). Luật này dùng ở cả ba chỗ: gossip `merge`, đọc theo quorum, và xử lý `WRITE` ở replica.
- **Sửa kèm:** replica trước đây nhận `WRITE` là ghi đè luôn. Giờ nó chỉ nhận nếu bản mới có `rank` lớn hơn, nên bản thua tới sau không đè được bản thắng.
- Việc ghi được tách thành `prepare` (đọc version) và `commit` (gửi bản ghi) để demo dựng lại được đúng tình huống hai client xen kẽ nhau.

```
[CLIENT 1] chuẩn bị ghi 'Dave' Ver 1 -> S1,S2,S3 | [CLIENT 2] chuẩn bị ghi 'Erin' Ver 1 -> S3,S4,S5
[SYSTEM] Trước gossip (cùng Ver, khác giá trị):
    S1: user3='Dave' (Ver 1)   S2: 'Dave'   S3: 'Erin'   S4: 'Erin'   S5: 'Erin'
[SYSTEM] Sau gossip (hội tụ sau 0.5s): client ID 2 > 1 nên 'Erin' thắng trên mọi replica
[CLIENT] Read key='user3' (NR=3) versions [S1:1, S2:1, S3:1] -> 'Erin'
```
(Đoạn trên đã gộp 5 dòng trạng thái thành 1 dòng cho gọn.)

**Hạn chế và điểm cần biết:**
- Phân thắng thua bằng ID client là last-writer-wins: bản `'Dave'` bị bỏ mà client 1 không được báo. Cả hai client đều nhận ACK.
- Ghi không có rollback: nếu một replica trong quorum ghi chết giữa chừng, `rpc` ném lỗi và các replica đã ghi vẫn giữ bản mới. Demo không tắt replica nào.
- Tombstone không bao giờ được dọn, nên bộ nhớ lớn dần theo số lần xóa. Hệ thật (ví dụ Cassandra) dọn sau một khoảng thời gian đủ dài để mọi node đã nhận.
- Thời gian hội tụ thay đổi theo mỗi lần chạy, vì peer được chọn ngẫu nhiên và các thread chạy không cố định.

**Bài tập số (slide 33–34):**
- N=7, NR=3, NW=5: 3+5=8 > 7 (PASS) và 5 > 3,5 (PASS).
- Ghi chịu được 7−5 = 2 node chết; đọc chịu được 7−3 = 4 node chết.
- Gossip 1024 node cần khoảng log₂1024 = 10 vòng.
- Push-Pull nhanh hơn Push ở các vòng cuối: lúc đó hầu hết node đã nhiễm, nên node chưa nhiễm tự đi **kéo** (pull) sẽ gần như chắc chắn gặp node có dữ liệu. Còn nếu chỉ push, phải chờ ai đó tình cờ chọn trúng đúng node chưa nhiễm.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Quorum Gifford | `QuorumClient` (NR, NW là tham số), `rank` chọn version cao nhất. Cấu hình sai luật bị từ chối bằng `ValueError` (phần 0 của demo) |
| Gossip Push-Pull 2 s | `Replica.gossip_loop`, `merge` |
| Tombstone | `QuorumClient.delete`, trường `is_tombstone` |

**Mô hình chạy:** 5 replica là 5 process riêng của hệ điều hành, chỉ trao đổi dữ liệu qua socket. Client và kịch bản demo chạy trong process chính.
