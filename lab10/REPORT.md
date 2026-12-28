# Lab 10 – Secure Group Multicast & ABAC (`lab10/secure_group.py`)

**Đề (slide 36–40):**
1. Cây khóa nhị phân LKH để đổi khóa nhóm khi có thành viên vào (Join) hoặc ra (Leave).
2. Mã hóa payload multicast bằng AES-256-GCM với khóa gốc của nhóm.
3. ABAC Policy Engine kiểm tra Subject, Action và Time.
4. In trace cho thấy số rekey block là O(log N).

**Vấn đề cần giải quyết:** cả nhóm dùng chung một khóa để đọc tin multicast. Mỗi khi có người vào hoặc ra, khóa đó phải đổi.
- Nếu chỉ có một khóa chung (Flat Group Key), khi một người rời nhóm thì server phải gửi khóa mới **riêng cho từng người còn lại**: N−1 tin nhắn.
- LKH xếp thành viên vào lá của một cây khóa. Khi đổi khóa, chỉ cần đổi các khóa trên **một đường** từ lá lên gốc: khoảng log N tin nhắn.

**Cây khóa (N=8, cao h=3):**
```
                 K_0                 <- khóa gốc = khóa nhóm
           K_1         K_2           <- KEK (khóa dùng để mã hóa khóa khác)
         K_3  K_4    K_5  K_6
        7  8  9 10  11 12 13 14      <- lá: khóa riêng của từng thành viên
```
Mỗi thành viên chỉ giữ khóa lá của mình và các khóa trên đường lên gốc: h + 1 = 4 khóa.
Ví dụ thành viên ở lá 14 giữ `K_14, K_6, K_2, K_0`.

**Cách làm:**
- **Key Server** là một TCP server (port 9701), giữ cây trong bộ nhớ, biết thành viên nào ở lá nào.
- **Client** mở một kết nối TCP và một thread nghe. Mỗi client có một khóa riêng đã đăng ký trước với server (chính là khóa lá).
- **"Multicast"** được giả lập bằng cách server gửi cùng một frame cho **mọi** socket đang nối, kể cả client chưa vào nhóm hoặc đã rời nhóm. Giống multicast thật: ai cũng nghe được, chỉ người có khóa mới đọc được.
- **Join:** mỗi khóa trên đường đi được đổi mới.
  - Người cũ nhận khóa mới qua multicast, mã hóa bằng **khóa cũ của chính nút đó**: h = 3 block.
  - Người mới nhận khóa qua unicast, mã hóa bằng khóa lá của họ.
- **Leave:** mỗi khóa trên đường đi được đổi mới, khóa mới mã hóa bằng khóa của **từng nút con**. Không tạo block nào cho lá của người rời. Các block xếp từ dưới lên, nên client giải mã được khóa tầng dưới rồi dùng nó mở block tầng trên.
- **Gửi tin:** client gửi yêu cầu publish cho server (mã hóa bằng khóa riêng). Server chạy ABAC, đạt thì mã hóa bằng `K_0` và multicast.
- **AES-256-GCM** vừa mã hóa vừa xác thực. Số version của khóa được đưa vào AAD, nên một block của version cũ không dùng lại được cho version mới.
- **ABAC:** `ALLOW IF Role == 'Publisher' AND Action == 'publish' AND 08:00 <= Time <= 18:00`. Thời gian là thuộc tính môi trường do demo truyền vào để thử được nhiều giờ khác nhau. Server còn kiểm tra thêm người gửi có còn trong nhóm không.

**Kịch bản và kết quả:**
1. Nhóm có 7 thành viên, `client_3` chưa vào nhưng đang nghe lén kênh. Gửi M1: thành viên đọc được, `client_3` thì không.
2. `client_3` vào nhóm: **3 block** rekey. `client_3` thử giải mã M1 đã ghi lại từ trước và **không được**. Tin M2 sau đó thì đọc được.
3. `client_7` rời nhóm nhưng vẫn nghe: **5 block** rekey (Flat Group Key cần 7 unicast). `client_7` không mở được block nào và không đọc được M3.
4. ABAC: Subscriber gửi tin bị từ chối; Publisher gửi lúc 23:30 bị từ chối; `client_7` đã rời bị từ chối; Publisher gửi lúc 17:59 được chấp nhận.

```
[CLIENT_3] Joining Group... LKH Rekey Sent: 3 Encrypted Blocks (h = log2 8 = 3).
[CLIENT_7] Received Rekey Msg (JOIN client_3) -> Updated Path Keys [K_2, K_0] to Root Key K_0 v9.
[CLIENT_7] Leaving Group... Executing Backward Secrecy Rekey.
[KEY_SERVER] Generated 5 Rekey Blocks (<= d*h = 2*3 = 6; Flat Group Key cần 7 unicast). Revoked client_7.
[CLIENT_7] Received Rekey Msg (LEAVE client_7) -> KHÔNG mở được block nào (vẫn giữ K_0 v9 cũ).
[ABAC_ENGINE] Policy Evaluation PASSED (Role = 'Publisher', Action = 'publish', Time = 11:00) -> Multicast Delivered.
[KEY_SERVER] Multicast Dispatch: AES-256-GCM Payload Encrypted under Root Key K_0 (v10).
[CLIENT_7] CANNOT decrypt message from client_1 (không có K_0 v10).
```

Cuối chương trình tự kiểm tra 2 mục trong Verification Checklist của slide 39 (người mới không đọc được tin cũ, người đã rời không đọc được tin mới) và đều `PASS`.

**Lưu ý khi bảo vệ:**
- **Leave ra 5 block chứ không phải 6 như trace mẫu.** Công thức `d × h = 6` trong slide là mức trần: mỗi tầng 2 block. Ở tầng thấp nhất, một trong hai nút con chính là lá của người vừa rời nên không cần block cho nó. Số thật là `d × h − 1 = 5`. Chương trình in con số thật và ghi rõ `<= d*h`.
- **Tên gọi Forward / Backward Secrecy.** Slide 12 gọi Join là "Forward Secrecy" và Leave là "Backward Secrecy", và trace trong code đi theo slide. Nhiều tài liệu khác gọi ngược lại (backward secrecy: người mới không đọc được tin cũ; forward secrecy: người đã rời không đọc được tin mới). Nội dung bảo đảm thì giống nhau, chỉ khác tên.
- Key Server là điểm tin cậy duy nhất và cũng là điểm chết duy nhất. Nó biết mọi khóa và đọc được mọi tin.

**Bài tập số (slide 33–34):**
- RSA với p=5, q=11: n=55, φ=40, e=3, d=27 (vì 3×27 = 81 = 2×40 + 1). Mã hóa 9 được 9³ mod 55 = 14; giải mã 14²⁷ mod 55 = 9.
- Diffie-Hellman với p=23, g=5, a=4, b=3: A = 5⁴ mod 23 = 4, B = 5³ mod 23 = 10, khóa chung K = 10⁴ mod 23 = 4³ mod 23 = 18.
- LKH với N=1024, d=2: cao h = 10; mỗi thành viên giữ 11 khóa; Leave cần 2×10 = 20 block, so với 1023 tin nhắn của Flat Group Key, giảm khoảng 98%.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| LKH, đổi khóa O(log N) | `KeyServer.join`, `leave` |
| AES-256-GCM | `encrypt`, `decrypt` |
| ABAC | `abac_check`, `KeyServer.publish` |
| Verification checklist | phần cuối của `main`, 3 mục PASS |

**Mô hình chạy:** các bên là thread trong một chương trình, chỉ trao đổi dữ liệu qua socket. Không phải các process riêng của hệ điều hành.
