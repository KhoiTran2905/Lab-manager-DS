# Lab 1 - Architecting Latency Hiding

## (A) Thông tin chung

| | |
|---|---|
| **Trường** | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Học phần** | INT1405 - Hệ thống Phân tán |
| **Sinh viên** | Trần Minh Khôi |
| **Mã sinh viên** | N23DCCN168 |
| **Email trường cấp** | n23dccn168@student.ptithcm.edu.vn |

## (B) Mô tả bài tập

**Nhóm:** Nhóm 1 - Bài tập Chuyên cần (Group 1 - Attendance Labs)

**Thuộc chương:** Lecture 01 - Overview of Distributed Systems ([slide 21](Lect01_Overview.pdf))

### Đề bài

**Practical Lab: Architecting Latency Hiding**

**The Mission:** Design and implement a client-server split layout to intentionally hide WAN latency, sustaining The Illusion of One.

- **Task 1** (Traditional Network - High Latency): Build a server-side registration form. Observe the round-trip latency penalty upon submitting faulty data.
- **Task 2** (Latency Hiding - Local Validation): Ship code to the client (JavaScript) to validate data formatting locally before transmission.
- **Task 3**: Measure and map the performance delta. Document which of Peter Deutsch's 8 False Assumptions your local validation mitigates.

## Cài đặt và chạy

Cần Node.js 18 trở lên.

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
cd lab1
npm install
npm start                   # = node server.js, mặc định giả lập trễ 300ms (đổi: LATENCY_MS=800 node server.js)
npm run measure             # (terminal khác) đo chênh lệch
```

Mở http://localhost:3000.

- **Task 1** – `server.js`: form được kiểm tra ở server (`POST /register`), mỗi lần nhập sai phải chờ một vòng mạng.
- **Task 2** – `public/validate.js`: kiểm tra ngay trên trình duyệt, chặn submit nếu sai → phản hồi tức thì.
  Server vẫn kiểm tra lại (không tin client).
- `public/rules.js`: luật kiểm tra **dùng chung** cho trình duyệt, server và `measure.js`,
  nên dữ liệu nào client cho qua thì server cũng chấp nhận (không mất thêm một vòng mạng vì hai bên lệch luật).
- **Task 3** – `measure.js`: đo thời gian phản hồi khi gửi dữ liệu sai.

## Ảnh chụp màn hình

Kiểm tra ở client: báo lỗi ngay, không gửi request.

![Lỗi do client báo](screenshots/form-client.png)

Kiểm tra ở server: gửi thẳng form sai, bỏ qua JavaScript; server trả 400 kèm lỗi sau một vòng mạng.

![Lỗi do server báo](screenshots/form-server.png)

Dữ liệu hợp lệ:

![Đăng ký thành công](screenshots/form-ok.png)

Kết quả đo (`npm run measure`):

![Kết quả đo](screenshots/measure.png)

## Kiến trúc

```
        TRÌNH DUYỆT (client)                     WAN ~300 ms            SERVER (Express)
+-----------------------------------+                        +-----------------------------------+
| Form đăng ký                      |                        | GET /          trả trang form     |
|   | submit                        |                        | GET /rules.js  file tĩnh          |
|   v                               |                        |                                   |
| validate.js --> rules.js          |                        | POST /register                    |
|   | sai: hiện lỗi ngay (~0,03 ms) |                        |   --> rules.js (kiểm tra LẠI)     |
|   |      KHÔNG gửi request        |                        |        | sai: 400 + trang báo lỗi |
|   | đúng -------------------------|---- POST /register --->|        | đúng: 200 thành công     |
+-----------------------------------+                        +-----------------------------------+
   Mục đích: phản hồi nhanh                                     Mục đích: quyết định cuối cùng
```

| | Client | Server |
|---|---|---|
| Vai trò | Báo lỗi nhanh, bớt vòng mạng | Có quyền quyết định, chống giả mạo |
| Bỏ qua được không? | Được (tắt JS, dùng `curl`) | Không |
| Giao diện giữa hai bên | Gửi `username`, `email`, `password`, `confirm` dạng form | Trả 200 hoặc 400 kèm HTML |

**Vì sao đẩy việc kiểm tra sang client:** mỗi lần nhập sai mà phải hỏi server thì tốn trọn một vòng mạng. Sai 3 lần là chờ thêm khoảng 1 giây. Kiểm tra tại chỗ thì chỉ lần gửi đúng mới phải đi qua mạng.

**Chống giả mạo:** gửi thẳng dữ liệu sai bằng `curl -d "username=ab" localhost:3000/register`, bỏ qua JavaScript, vẫn bị server trả 400. Dữ liệu người dùng được escape trước khi in lại vào trang để chống XSS.

## Kết quả đo (LATENCY_MS=300)

| Cách kiểm tra | Thời gian phản hồi |
|---|---|
| Server-side | ~325–360 ms (trễ mạng + xử lý) |
| Client-side | ~0.03–0.05 ms |

## Các "8 False Assumptions" (Peter Deutsch) được giảm nhẹ

1. **The network is reliable** – lỗi nhập liệu được bắt ngay tại client, không cần mạng.
2. **Latency is zero** – đây là giả định chính: client không phải chờ round-trip để biết mình nhập sai.
3. **Bandwidth is infinite** – bớt các request lỗi gửi lên server.
4. **Transport cost is zero** – ít request hơn nên server/mạng tốn ít tài nguyên hơn.

Lưu ý: validate ở client chỉ để trải nghiệm người dùng nhanh; server **vẫn phải** kiểm tra lại.
