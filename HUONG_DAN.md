# Hướng dẫn chạy và giải thích 11 bài lab

Không có lab 6, vì slide Lect06 không có đề lab.

Đọc file này là đủ để chạy và hiểu từng bài. Bài tập số và phần review chi tiết nằm trong [README.md](README.md).

[1. Cài đặt](#1-cài-đặt-một-lần) · [2. Chạy](#2-chạy) · [3. Đã làm đủ chưa?](#3-đã-làm-đủ-chưa) · [4. Giải thích từng bài](#4-giải-thích-từng-bài)

## 1. Cài đặt (một lần)

Cần Python 3 và Node.js. Mở PowerShell tại thư mục `Lab_manager`:

```powershell
pip install cryptography flask
cd lab1; npm install; cd ..
```

## 2. Chạy

Mọi lệnh đều gõ tại thư mục `Lab_manager`.

**Lab 1** là web, cần hai cửa sổ PowerShell:

```powershell
node lab1/server.js     # cửa sổ 1: mở http://localhost:3000, Ctrl+C để dừng
node lab1/measure.js    # cửa sổ 2: đo thời gian
```

**Lab 2 → 12**, chạy hết một lượt (khoảng 25 giây):

```powershell
$env:PYTHONIOENCODING = "utf-8"
$labs = "lab2/mini_dht","lab3/logical_clocks","lab4/bully_election","lab5/two_phase_commit","lab7/session_proxy","lab8/gossip_quorum","lab9/secure_rpc","lab10/secure_group","lab11/client_demo","lab12/dfs_simulator"
foreach ($l in $labs) { "`n===== $l ====="; python "$l.py"; if ($LASTEXITCODE -ne 0) { "LỖI: $l" } }
```

Chạy riêng một bài: `python lab2/mini_dht.py`. Bài nào cũng tự tạo server, chạy kịch bản rồi tự tắt.

| Gặp lỗi | Cách xử lý |
|---|---|
| `UnicodeEncodeError` | Chạy dòng `$env:PYTHONIOENCODING = "utf-8"` trước |
| `WinError 10048` hoặc `EADDRINUSE` | Cổng đang bị chiếm: tắt lần chạy trước rồi chạy lại |
| `No module named ...` | Chưa cài thư viện, xem mục 1 |

## 3. Đã làm đủ chưa?

Cả 11 bài đều chạy được. Phần code đạt yêu cầu đề; phần còn thiếu chủ yếu là **báo cáo thiết kế**.

| Lab | Đề yêu cầu | Code | Còn thiếu so với đề |
|---|---|---|---|
| 1 | Form kiểm tra ở server và ở client, đo chênh lệch, nêu giả định sai nào được giảm nhẹ | Đủ | – |
| 2 | DHT qua socket, finger table O(log N), tìm được dịch vụ khi nó đổi địa chỉ | Đủ | Chưa xử lý khi một node DHT chết |
| 3 | 3 thread + queue, Lamport, Vector, báo xung đột | Đủ | – |
| 4 | 5 tiến trình socket, Bully, tắt P5 thì bầu P4 | Đủ | Báo cáo 2 trang (10%) |
| 5 | 1 coordinator + 3 participant, WAL, vote abort, khôi phục | Đủ | Báo cáo (10%) |
| 7 | Proxy, V_read / V_write, 2 bảo đảm, lấy write còn thiếu | Đủ | Báo cáo (10%) |
| 8 | 5 replica, quorum, gossip 2 giây, tombstone | Đủ | – |
| 9 | KDC, AES-CBC, HMAC, chống replay | Đủ | – |
| 10 | Cây khóa LKH, AES-256-GCM, ABAC, log O(log N) | Đủ | Báo cáo (10%, gộp với cấu trúc code) |
| 11 | REST, status code, JWT, HATEOAS, OpenAPI | Đủ | – |
| 12 | File handle, close-to-open, nhân bản 2x, log RPC | Đủ | Báo cáo (15%, gộp với chất lượng code) |

**Cần biết khi bảo vệ:** đề lab 8, 9, 12 ghi "process", còn ở đây mỗi "máy" là một thread có socket riêng trong cùng một chương trình. Cách này dễ chạy và dễ xem log hơn, nhưng không phải tiến trình riêng.

## 4. Giải thích từng bài

Mỗi bài gồm: **Vấn đề** → **Ý tưởng** → **Đọc code theo thứ tự** → **Xem gì trên màn hình**.

### Lab 1 – Che giấu độ trễ (`lab1/`)

**Vấn đề.** Điền form sai, phải chờ gửi lên server rồi mới biết.

**Ý tưởng.** Cho trình duyệt tự kiểm tra trước. Server vẫn kiểm tra lại, vì người dùng có thể bỏ qua phần kiểm tra ở trình duyệt.

**Đọc code theo thứ tự:**
1. `public/rules.js` – hàm `validateForm()` chứa luật (username ≥ 4 ký tự, email đúng dạng...). Trình duyệt và server **dùng chung** file này nên không bao giờ lệch nhau.
2. `public/validate.js` – khi bấm Đăng ký, gọi `validateForm()`. Có lỗi thì `e.preventDefault()` chặn gửi và hiện lỗi ngay.
3. `server.js` – `setTimeout(next, LATENCY_MS)` làm mọi request chậm 300ms để giả mạng xa. `POST /register` kiểm tra lại lần nữa.
4. `measure.js` – gửi dữ liệu sai 5 lần theo cả hai cách rồi lấy trung bình.

**Xem gì.** Server khoảng 330–370 ms, client dưới 0,1 ms.

### Lab 2 – Mini DHT kiểu Chord (`lab2/mini_dht.py`)

**Vấn đề.** Tìm một dịch vụ theo **tên**, kể cả khi địa chỉ của nó thay đổi, mà không cần một máy chủ trung tâm.

**Ý tưởng.** Xếp 10 node lên một vòng tròn đánh số 0..63. Tên được băm ra một số; node đầu tiên có ID ≥ số đó sẽ giữ địa chỉ. Mỗi node có bảng đường tắt (finger table) trỏ tới các điểm cách nó 1, 2, 4, 8, 16, 32 nên mỗi bước nhảy bỏ qua khoảng nửa quãng đường: O(log N).

**Đọc code theo thứ tự:**
1. `h(key)` – băm tên thành số 0..63.
2. `Node.build_fingers()` – lập bảng đường tắt.
3. `Node.handle()` – trả lời câu "ai giữ khóa này?":
   ```python
   if between(key, self.id, sid):
       return {"id": sid, "port": sport, "hops": hops + 1}
   ```
   Khóa nằm giữa mình và node kế tiếp thì node kế tiếp giữ. Nếu không, hỏi tiếp node gần khóa nhất do `closest_preceding()` chọn.
4. `Client.register()` / `resolve()` / `send()` – đăng ký, tìm địa chỉ, nhắn tin.

**Xem gì.** `alice` băm ra 40 nên lưu ở Node 42. Alice đổi cổng 9200 → 9201, đăng ký lại, và tin nhắn vẫn tới.

### Lab 3 – Đồng hồ logic (`lab3/logical_clocks.py`)

**Vấn đề.** Các máy không có đồng hồ chung, làm sao biết việc nào xảy ra trước?

**Ý tưởng.** Đếm sự kiện thay cho xem giờ. Lamport dùng **một** số. Vector dùng **một số cho mỗi tiến trình**, nên còn phát hiện được hai việc *song song* (không việc nào biết việc kia).

Sơ đồ thread: mỗi tiến trình là một thread, chỉ nhận tin qua hàng đợi của mình.

```
 [Thread P0] ---put---> (queue P1) ---get---> [Thread P1]
      \                                          /
       \-----put---> (queue P2) <---put---------/
                          |
                          +---get---> [Thread P2]      (các chiều còn lại tương tự)
```

**Đọc code theo thứ tự:**
1. `Process.tick()` – mỗi sự kiện: Lamport +1, ô của mình trong vector +1.
2. `Process.send()` – tick rồi gửi kèm bản sao đồng hồ.
3. `Process.receive()` – lấy giá trị lớn hơn rồi cộng 1:
   ```python
   self.lamport = max(self.lamport, lam) + 1
   self.vector = [max(a, b) for a, b in zip(self.vector, vec)]
   self.vector[self.pid] += 1
   ```
4. `concurrent(a, b)` – không vector nào ≤ vector kia thì là song song, in `CONFLICT`.
5. `run()` – mỗi tiến trình làm 6 việc ngẫu nhiên, chờ nhau (`all_done`), rồi nhận nốt tin còn lại.

**Xem gì.** Ví dụ `[2, 0, 0] || [0, 2, 0]`: P0 và P1 chưa biết gì về nhau. Thứ tự dòng in mỗi lần chạy có thể khác, vì các thread chạy song song.

### Lab 4 – Bầu leader Bully (`lab4/bully_election.py`)

**Vấn đề.** Leader chết, các máy còn lại phải tự chọn leader mới.

**Ý tưởng.** Máy có ID lớn nhất còn sống sẽ thắng. Ai phát hiện leader chết thì hỏi các máy có ID lớn hơn; không ai trả lời thì tự lên làm leader.

| Tin nhắn | Nghĩa |
|---|---|
| `HEARTBEAT` | Leader báo "tôi còn sống", mỗi 0,3 giây |
| `ELECTION` | "Có ai lớn hơn tôi còn sống không?" |
| `OK` | "Có tôi đây, để tôi lo" |
| `COORDINATOR` | "Từ giờ tôi là leader" |

**Đọc code theo thứ tự:**
1. `Process.run()` – vòng lặp chính: gửi heartbeat nếu là leader, nhận tin, quá 1 giây không nghe leader thì mở bầu cử.
2. `Process.start_election()` – gửi `ELECTION` cho các ID lớn hơn rồi chờ 0,5 giây. Không có `OK` thì thành leader.
3. `Process.on_message()` – xử lý 4 loại tin ở trên.
4. Phần `__main__` – tắt P5. Nó cố ý để P2 phát hiện trước cho giống log mẫu trong slide.

**Xem gì.** P5 chết → P2 gọi bầu cử → P3, P4 trả `OK` → P4 hỏi P5 không được → P4 thành leader.

### Lab 5 – Two-Phase Commit (`lab5/two_phase_commit.py`)

**Vấn đề.** Một giao dịch chạy trên 3 máy thì hoặc cả 3 cùng commit, hoặc cả 3 cùng hủy.

**Ý tưởng.** Pha 1: coordinator hỏi "commit được không?". Pha 2: tất cả đồng ý thì `GLOBAL_COMMIT`, chỉ một máy từ chối là `GLOBAL_ABORT`. Mọi quyết định được ghi vào file log (WAL) **trước khi** gửi đi, để crash xong còn biết mình đang làm dở gì.

**Đọc code theo thứ tự:**
1. `WAL.append()` – ghi log; `os.fsync()` buộc dữ liệu xuống đĩa thật.
2. `Coordinator.execute()` – chạy hai pha:
   ```python
   if all(v and v["vote"] == "VOTE_COMMIT" for v in votes.values()):
       decision = "GLOBAL_COMMIT"
   ```
3. `Participant.handle()` – bị khóa thì vote ABORT, không thì vote COMMIT.
4. `Participant.recover()` – khởi động lại, đọc log. Dòng cuối là `VOTE_COMMIT` nghĩa là "đã hứa nhưng chưa biết kết quả", nên hỏi lại coordinator.

**Xem gì.** Tx 101 bị hủy vì P3 đang khóa. Tx 102 vẫn commit dù P2 crash giữa chừng; P2 sống lại, đọc log và commit nốt. Log nằm ở `lab5/logs/`.

### Lab 7 – Session Proxy (`lab7/session_proxy.py`)

**Vấn đề.** Có 3 server chưa đồng bộ. Bạn ghi ở S1, rồi bị chuyển sang S2 và không thấy thứ mình vừa ghi.

**Ý tưởng.** Đặt một proxy ở giữa, nhớ giúp client hai điều: `V_write` (đã ghi gì) và `V_read` (đã đọc gì). Server nào chưa có đủ những thứ đó thì phải lấy bù trước khi trả lời.
- **Read-Your-Writes:** luôn thấy thứ mình đã ghi.
- **Monotonic Reads:** đã thấy bản mới thì không bao giờ thấy lại bản cũ.

**Đọc code theo thứ tự:**
1. `SessionProxy.write()` / `read()` – sau mỗi lần ghi/đọc, cập nhật `V_write` / `V_read`.
2. `SessionProxy.make_fresh()` – **phần quan trọng nhất**:
   ```python
   need = merge(self.v_read, self.v_write)
   if dominates(server.clock, need):
   ```
   Server đã có đủ thì đọc luôn. Thiếu thì lấy phần thiếu từ server khác.
3. `Server.missing_writes()` / `apply()` – tìm và áp các write còn thiếu, đúng thứ tự.
4. `Server.install()` – hai server cùng ghi một key thì write có nhãn lớn hơn thắng.

**Xem gì.** Phần đầu in `Guarantee Preserved`. Phần cuối **cố ý tắt** proxy nên in `VI PHẠM`, để so sánh.

### Lab 8 – Gossip và Quorum (`lab8/gossip_quorum.py`)

**Vấn đề.** Dữ liệu có 5 bản sao trên 5 máy. Đọc và ghi bao nhiêu bản thì không gặp dữ liệu cũ? Và nếu ghi vào 3/5 bản sao thì 2 bản còn lại bị cũ, ai cập nhật cho chúng?

**Ý tưởng – quorum.** Gọi NR là số bản đọc, NW là số bản ghi, N = 5:
- `NR + NW > N`: nhóm đọc luôn trùng nhóm ghi ít nhất một bản, nên luôn thấy bản mới nhất.
- `NW > N/2`: hai lần ghi luôn trùng nhau ít nhất một bản, nên không ghi đè lẫn nhau.

**Ý tưởng – gossip.** "Buôn chuyện": mỗi 2 giây, một replica chọn ngẫu nhiên một replica khác để trao đổi toàn bộ dữ liệu, bản mới hơn thắng. Xóa thì không xóa thật mà ghi dấu **tombstone**, nếu không replica chưa biết sẽ gửi dữ liệu cũ lại và nó "sống dậy".

**Đọc code theo thứ tự:**
1. `rank()` – bản nào mới hơn? So version trước, bằng nhau thì so ID của client.
2. `Replica.handle()` – nhận `READ`, `WRITE`, `PUSH_PULL`.
3. `Replica.merge()` – với mỗi key, giữ bản có `rank` lớn hơn.
4. `Replica.gossip_loop()` – thread chạy nền, cứ khoảng 2 giây trao đổi một lần.
5. `QuorumClient` – `prepare()` hỏi version hiện tại, `commit()` ghi vào NW bản; `read()` đọc NR bản; `delete()` là ghi tombstone.

**Xem gì.** Năm phần: ghi → gossip lan ra cả 5 → xóa bằng tombstone → xóa thật thì `Carol` sống lại → hai client ghi cùng lúc, `Erin` thắng ở mọi nơi.

### Lab 9 – Secure RPC và KDC (`lab9/secure_rpc.py`)

**Vấn đề.** Alice muốn gọi lệnh trên máy Bob, nhưng hai bên chưa có khóa chung và đường truyền bị nghe lén.

**Ý tưởng.** Cả hai đều tin KDC. KDC phát một khóa phiên dùng chung (Needham-Schroeder):

```
(1) Alice -> KDC   : tôi muốn nói chuyện với Bob
(2) KDC   -> Alice : khóa phiên + vé (vé chỉ Bob mở được)
(3) Alice -> Bob   : vé + một câu đố
(4) Bob   -> Alice : lời giải (chứng tỏ là Bob) + câu đố của Bob
(5) Alice -> Bob   : lời giải (chứng tỏ là Alice)
```

| Mối nguy | Cách chống |
|---|---|
| Nghe lén | Mã hóa AES-CBC |
| Sửa gói tin | HMAC-SHA256 |
| Gửi lại gói cũ (replay) | Nonce: số chỉ dùng một lần |

**Đọc code theo thứ tự:**
1. `seal()` – mã hóa rồi gắn HMAC. `unseal()` – kiểm tra HMAC **trước**, đúng mới giải mã.
2. `KDC.handle()` – tạo khóa phiên và vé (bước 2).
3. `Alice.login()` – bước 1, 3, 5. `Bob.handle()` – bước 4 và nhận RPC.
4. Trong `Bob.handle()`, dòng chống replay:
   ```python
   if req["nonce"] in s["seen"]:
   ```
5. `main()` – đóng vai kẻ tấn công: gửi lại gói, lật 1 bit (`tamper()`), phát lại response cũ.

**Xem gì.** `REPLAY DETECTED`, `HMAC Verification FAILED`, `RESPONSE REPLAY DETECTED`: cả ba đòn tấn công đều bị chặn.

### Lab 10 – Nhóm bảo mật LKH và ABAC (`lab10/secure_group.py`)

**Vấn đề.** Cả nhóm dùng chung một khóa. Có người ra thì phải đổi khóa, và nếu gửi riêng cho từng người thì tốn N gói.

**Ý tưởng.** Xếp khóa thành cây. Mỗi người giữ các khóa từ lá của mình lên gốc (4 khóa); gốc K_0 là khóa nhóm. Có người vào/ra thì chỉ đổi các khóa trên **một đường** lá → gốc: O(log N) gói.

```
               K_0              <- khóa nhóm
         K_1         K_2
       K_3  K_4    K_5  K_6
      7  8  9 10  11 12 13 14   <- lá: mỗi lá là một thành viên
```

Ví dụ người ở lá 12 rời nhóm: chỉ đổi K_5, K_2, K_0. Khóa mới được mã hóa bằng khóa mà người đó không có.

**ABAC:** chỉ cho gửi tin khi vai trò là `Publisher` **và** giờ từ 08:00 đến 18:00.

**Đọc code theo thứ tự:**
1. `path_to_root()` – đường từ lá lên gốc, ví dụ `9 → [4, 1, 0]`.
2. `KeyServer.join()` – khóa mới mã hóa bằng khóa **cũ** của chính nút đó; người mới nhận riêng.
3. `KeyServer.leave()` – khóa mới mã hóa bằng khóa của các nút **con** (bỏ lá vừa rời).
4. `Client.apply_blocks()` – client tìm gói mình mở được để lấy khóa mới.
5. `abac_check()` và `KeyServer.publish()` – xét quyền rồi mới phát tin, mã hóa bằng K_0.

**Xem gì.** Vào = 3 gói, ra = 5 gói (gửi riêng từng người cần 7). Cuối bài 3 dòng `PASS`: người mới không đọc được tin cũ, người đã rời không đọc được tin mới, người còn lại đọc được.

### Lab 11 – REST Order Service (`lab11/`)

**Vấn đề.** Làm dịch vụ quản lý đơn hàng đúng chuẩn REST, có đăng nhập.

**Ý tưởng.** Một đơn hàng là một địa chỉ (`/api/v1/orders/102`), hành động là động từ HTTP (GET, POST, PUT, DELETE).

```
CREATED --pay--> PAID --ship--> SHIPPED
   \--cancel--> CANCELLED
```

| Mã | Khi nào |
|---|---|
| 200 / 201 / 204 | Thành công / tạo mới / đã xóa |
| 400 | Dữ liệu gửi lên sai |
| 401 / 403 | Chưa đăng nhập / không đủ quyền (chỉ `staff` được ship) |
| 404 | Không có đơn này |
| 409 | Sai trạng thái, ví dụ xóa đơn đã thanh toán |

- **JWT:** thẻ đăng nhập có chữ ký. Server chỉ cần kiểm tra chữ ký, không phải nhớ ai đang đăng nhập.
- **HATEOAS:** mỗi response kèm `_links` là danh sách việc được làm tiếp. Đơn đã `PAID` chỉ còn link `ship`, không còn `pay`.

**Đọc code theo thứ tự:**
1. `order_service.py` → `make_token()` / `verify_token()` – tạo và kiểm tra JWT.
2. `jwt_filter()` – chạy trước mọi request, thiếu token là trả 401.
3. `links_for()` – tạo `_links` theo trạng thái đơn.
4. `create_order()`, `get_order()`, `replace_order()`, `delete_order()` – bốn thao tác chính.
5. `transition()` – pay / cancel / ship, sai trạng thái thì trả 409.
6. `client_demo.py` – bật server rồi gọi thử 18 tình huống. `openapi.yaml` – tài liệu mô tả API.

**Xem gì.** Dòng `[HTTP ...]` là log của server, dòng `client:` là thứ client nhận. Cuối bài có 18 dòng `PASS`.

### Lab 12 – Hệ thống file phân tán (`lab12/dfs_simulator.py`)

**Vấn đề.** Nhiều client dùng chung file: muốn nhanh thì phải cache, muốn không mất dữ liệu thì phải nhân bản.

**Ý tưởng – phần NFS (cache).** Client giữ bản sao của file:

| Thao tác | Client làm gì |
|---|---|
| OPEN | Luôn hỏi server `mtime` (giờ sửa cuối); khác thì tải lại |
| READ | Trong 1 giây (TTL) thì đọc cache luôn, **có thể ra bản cũ**; hết TTL thì hỏi lại |
| WRITE | Chỉ ghi vào bộ nhớ của mình |
| CLOSE | Lúc này mới đẩy lên server |

Nên người khác chỉ thấy bản mới sau khi **bên ghi CLOSE** và **bên đọc OPEN**: *close-to-open*.

**Ý tưởng – phần HDFS (nhân bản).** Cắt file thành chunk 16 byte, mỗi chunk lưu trên 2 trong 3 DataNode. Một DataNode chết thì chép lại cho đủ 2.

**Đọc code theo thứ tự:**
1. `Server.make_handle()` – tạo file handle từ (volume, inode, generation). Xóa rồi tạo lại file thì generation tăng, handle cũ bị từ chối (`ESTALE`).
2. `Server.handle()` – nhận các RPC: CREATE, LOOKUP, GETATTR, READ, WRITE, REMOVE.
3. `Client.open()` / `read()` / `write()` / `close()` và `revalidate()` – đúng như bảng trên.
4. `Server.store()` – cắt chunk, chọn 2 DataNode đang giữ ít chunk nhất.
5. `Server.monitor()` → `re_replicate()` – DataNode im lặng quá 0,7 giây thì coi là chết và chép bù.
6. `Server.read_chunk()` – kiểm tra CRC-32, bản hỏng thì đọc bản kia và sửa lại.

**Xem gì.** Sáu kịch bản, cuối bài có 8 dòng `PASS`. Thư mục `lab12/datanodes/` chứa các chunk thật.

**Giới hạn:** chỉ chịu được một DataNode chết; trong 0,7 giây trước khi phát hiện, đọc file có chunk ở DataNode đó sẽ lỗi.
