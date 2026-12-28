# Lab 9 – Secure RPC & KDC (`lab9/secure_rpc.py`)

**Đề (slide 39–40):** 3 tiến trình socket: KDC, Client (Alice) và Server (Bob).
1. Xác thực bằng Needham-Schroeder.
2. Mã hóa RPC bằng AES-CBC với khóa phiên K_AB.
3. Gắn HMAC-SHA256 vào mọi message.
4. Dùng nonce để chống gửi lại gói tin (replay).

**Needham-Schroeder (bản khóa đối xứng):**
```
(1) A  -> KDC : A, B, R_A1
(2) KDC -> A  : E_KA( R_A1, B, K_AB, Ticket )      Ticket = E_KB( A, K_AB )
(3) A  -> B   : Ticket, E_KAB( R_A2 )
(4) B  -> A   : E_KAB( R_A2 - 1, R_B )
(5) A  -> B   : E_KAB( R_B - 1 )
```
- Bước 2: Alice kiểm tra `R_A1` khớp, nên biết đây là câu trả lời mới chứ không phải bị phát lại.
- Bước 4: Bob trả `R_A2 − 1`, chứng tỏ Bob giải mã được Ticket, tức Bob là thật.
- Bước 5: Alice trả `R_B − 1`, chứng tỏ Alice có K_AB, tức Alice là thật.

**Cách làm:**
- KDC (port 9601) và Bob (port 9602) là 2 TCP server, mỗi bên một process riêng; Alice là client ở process thứ ba. Bob chỉ được đưa K_B, Alice chỉ dùng K_A, còn KDC giữ cả hai.
- `seal(key, obj)` mã hóa và gói tin theo kiểu **Encrypt-then-MAC**:
  1. Tạo IV ngẫu nhiên.
  2. Mã hóa bằng AES-256-CBC (padding PKCS7).
  3. Tính HMAC-SHA256 trên `IV + ciphertext`.
  - Từ mỗi khóa tách ra khóa AES và khóa HMAC riêng.
- `unseal` **kiểm tra HMAC trước**, đúng thì mới giải mã. Gói bị sửa sẽ bị từ chối ngay.
- **Chống replay:** mỗi RPC có một nonce ngẫu nhiên. Bob nhớ các nonce đã dùng trong phiên, nên gói trùng nonce sẽ bị từ chối.

**Kịch bản và kết quả:**
1. Bắt tay qua KDC, kết thúc với `Secure Channel Established with Server_Bob!`
2. `Write('Balance', 500)` và `Read('Balance')` cho `HMAC Verified OK`, trả về 500.
3. **Replay:** kẻ tấn công gửi lại y nguyên gói `Write('Balance', 600)`, và server báo `REPLAY DETECTED!`
4. **Sửa gói:** kẻ tấn công lật 1 bit trong gói `Write('Balance', 999)`, và server báo `HMAC Verification FAILED`. Đọc lại, Balance vẫn là 600.
5. **Replay response:** Balance đã đổi thành 50. Kẻ tấn công chặn response thật của `Read('Balance')` và phát lại response cũ (Balance = 600). Client báo `RESPONSE REPLAY DETECTED!` và bỏ qua; đọc lại ra 50.

**Đã sửa sau review:**
- **Lỗi cũ:** chống replay mới làm một chiều. Bob kiểm tra nonce của request, nhưng Alice không kiểm tra nonce trong response (hàm `send` chỉ lấy `result`). Một response cũ vẫn có HMAC đúng, nên kẻ tấn công có thể phát lại nó cho một request mới và Alice sẽ tin.
- **Cách sửa:** Alice nhớ nonce của từng gói đã gửi và so với nonce trong response. Không khớp thì bỏ qua.
- **Sửa kèm:** mỗi gói ghi thêm chiều đi (`dir` = `req` hoặc `resp`) bên trong phần được mã hóa. Hai chiều dùng chung khóa K_AB, nên nếu không có trường này, kẻ tấn công có thể gửi ngược một request về cho Alice làm response (reflection).
- Alice cũng kiểm tra HMAC của response trong `try`, thay vì để chương trình dừng khi response bị sửa.

```
[ATTACKER] Chặn response thật, phát lại response cũ (Balance = 600) cho client...
[CLIENT] RESPONSE REPLAY DETECTED! Response mang nonce 332412424, request vừa gửi là 174335966 -> bỏ qua.
[CLIENT] Response nonce khớp | RPC result = 50
```

**Hạn chế và điểm cần biết:**
- Needham-Schroeder gốc có lỗ hổng: nếu K_AB cũ bị lộ, kẻ tấn công có thể phát lại Ticket cũ (slide 28). Cách sửa của Denning-Sacco là thêm timestamp vào Ticket. Bản lab này chưa làm phần đó, và Ticket cũng chưa có thời hạn.
- Tập nonce đã dùng (`seen`) lớn dần mãi trong suốt phiên. Hệ thật thường kèm timestamp để chỉ cần nhớ nonce trong một khoảng thời gian.
- Khóa dài hạn K_A, K_B được sinh sẵn khi chương trình khởi động (coi như đã đăng ký với KDC từ trước).

**Bài tập số (slide 37–38):**
- RSA với p=3, q=11: n=33, φ=20, e=3, d=7. Mã hóa 4 được 31, giải mã 31 được lại 4.
- 100 máy dùng khóa đôi một cần 4950 khóa; dùng KDC chỉ cần 100 khóa.
- Threshold signature với c=2 server bị chiếm: cần m = c+1 = 3 phần chữ ký.
- Diffie-Hellman với p=23, g=5, a=6, b=15: A=8, B=19, khóa chung K=2.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Needham-Schroeder, K_AB | `KDC.handle`, `Alice.login`, `Bob.handle` |
| AES-CBC + HMAC-SHA256 | `seal`, `unseal` |
| Chống replay | `Bob.handle` (tập `seen`), `Alice.send` |

**Mô hình chạy:** 3 process riêng của hệ điều hành (dòng đầu của trace in PID), chỉ trao đổi dữ liệu qua socket. Cuối chương trình tự kiểm tra 4 mục.
