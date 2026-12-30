# Lab 11 – RESTful Order Management Service & OpenAPI (`lab11/`)

**Đề (slide 38–39):** dịch vụ REST mức Richardson Level 2 trở lên, có tài liệu OpenAPI 3.0.
1. Resource URI `/api/v1/orders` với GET, POST, PUT, DELETE.
2. Status code: 200, 201, 400, 404, 409.
3. Bộ lọc xác thực JWT Bearer Token.
4. HATEOAS `_links` cho các bước chuyển trạng thái (Pay, Cancel, Ship).
5. File OpenAPI 3.0 YAML hợp lệ.

**File:**
| File | Vai trò |
|---|---|
| `order_service.py` | Server Flask. Chạy riêng: `python lab11/order_service.py` (port 5000) |
| `client_demo.py` | Tự bật server trên port 5011 rồi gọi thử toàn bộ kịch bản qua HTTP thật |
| `openapi.yaml` | Hợp đồng OpenAPI 3.0.3. Server cũng trả file này ở `GET /api/v1/openapi.yaml` |

**Vòng đời đơn hàng:**
```
CREATED --pay--> PAID --ship--> SHIPPED
   \--cancel--> CANCELLED
```

**Bảng API:**
| Verb + URI | Việc làm | Status code |
|---|---|---|
| `POST /auth/login` | Đăng nhập, nhận JWT | 200, 400, 401 |
| `GET /orders` (`?status=`) | Danh sách đơn | 200 |
| `POST /orders` | Tạo đơn, trả header `Location` | 201, 400 |
| `GET /orders/{id}` | Xem một đơn | 200, 404 |
| `PUT /orders/{id}` | Thay toàn bộ `item`, `quantity` | 200, 400, 404, 409 |
| `DELETE /orders/{id}` | Xóa đơn | 204, 404, 409 |
| `POST /orders/{id}/pay` \| `cancel` \| `ship` | Chuyển trạng thái | 200, 403 (ship), 404, 409 |

Mọi URI dưới `/orders` đều cần `Authorization: Bearer <token>`, thiếu hoặc sai thì 401.

**Cách làm:**
- **Mức Richardson:** URI là danh từ (Level 1), dùng đúng verb và status code (Level 2), có `_links` (Level 3).
- **409 Conflict** dùng khi request đúng định dạng nhưng **trái với trạng thái hiện tại**: xóa đơn đã thanh toán, thanh toán hai lần, sửa đơn đã giao.
- **JWT (HS256)** tự viết bằng `hmac` và `base64` của thư viện chuẩn, để thấy rõ cấu trúc `header.payload.signature`.
  - Payload chứa `sub` (tên), `role`, `exp` (hạn dùng).
  - Server kiểm tra chữ ký **trước** rồi mới đọc payload, và luôn tính bằng HS256 chứ không tin trường `alg` do client gửi.
  - Server **không giữ session**: mọi thông tin người dùng nằm trong token. Đây là ràng buộc Stateless của REST, nên request nào cũng có thể vào bất kỳ server nào sau load balancer.
- **Bộ lọc** là `before_request` của Flask, chạy trước mọi handler. `after_request` in trace theo mẫu của slide.
- **HATEOAS:** hàm `links_for` chỉ đưa ra những bước **hợp lệ** với trạng thái hiện tại.

  | Trạng thái | `_links` (ngoài `self`, `collection`) |
  |---|---|
  | CREATED | `update`, `pay`, `cancel`, `delete` |
  | PAID | `ship` |
  | SHIPPED | — |
  | CANCELLED | `delete` |

  Client demo không tự ghép URL `/pay`, `/ship`: nó đọc `href` và `method` trong `_links` của response trước rồi gọi theo.
- **Idempotent:** PUT và DELETE gửi lại nhiều lần thì trạng thái server vẫn như gửi một lần (DELETE lần hai trả 404 nhưng server không đổi gì thêm). POST tạo đơn thì không idempotent: gửi hai lần ra hai đơn.
- **Phân quyền:** `ship` chỉ dành cho role `staff`. Role lấy từ JWT, sai role thì 403.

**Kết quả (rút gọn, giống trace mẫu slide 39):**
```
[HTTP GET /api/v1/orders] -> 401 UNAUTHORIZED | Thiếu header Authorization: Bearer <token>
[HTTP POST /api/v1/orders] -> 201 CREATED | JWT Validated (alice/customer) | Order 102 created (state CREATED).
[HTTP GET /api/v1/orders/102] -> 200 OK | JWT Validated (alice/customer) | Payload + HATEOAS _links returned.
[HTTP POST /api/v1/orders/102/pay] -> 200 OK | JWT Validated (alice/customer) | State Updated to PAID.
[HTTP DELETE /api/v1/orders/102] -> 409 CONFLICT | JWT Validated (alice/customer) | Cannot delete paid order.
[HTTP POST /api/v1/orders/102/ship] -> 403 FORBIDDEN | JWT Validated (alice/customer) | Chỉ role 'staff' được ship đơn hàng
[HTTP POST /api/v1/orders/102/ship] -> 200 OK | JWT Validated (staff/staff) | State Updated to SHIPPED.
```
Demo kiểm tra 18 tình huống và cả 18 đều ra đúng status code mong đợi. Trong đó có 4 tình huống về JWT: không có token, sai mật khẩu, token bị sửa payload (tự đổi role thành `staff`), token hết hạn.

**Kiểm tra `openapi.yaml`:** đã chạy qua `openapi-spec-validator` và hợp lệ theo OpenAPI 3.0.3. Đã so với các route trong code: 9 operation khớp cả hai phía. Hai bước kiểm tra này làm bằng tay một lần, không nằm trong `client_demo.py`.

**Lưu ý khi bảo vệ:**
- File YAML được **viết tay** (design-first), không sinh tự động từ code. Sửa route thì phải sửa cả file này.
- Dữ liệu lưu trong bộ nhớ, tắt server là mất. Tài khoản mẫu (`alice` / `staff`) và mật khẩu viết thẳng trong code, chỉ để làm lab.
- Khóa ký JWT sinh ngẫu nhiên mỗi lần bật server, nên token cũ hết dùng được sau khi khởi động lại. Muốn cố định thì đặt biến môi trường `JWT_SECRET`.
- JWT không thu hồi được trước hạn (đây là cái giá của stateless). Đơn hàng có trường `owner` nhưng chưa giới hạn "chỉ chủ đơn mới được sửa".
- Chạy bằng server phát triển của Flask qua HTTP thường. Dùng thật thì cần HTTPS, vì token đi trong header ở dạng đọc được.

**Bài tập số (slide 36):**
- Cùng 200 byte dữ liệu: SOAP 1400 byte, REST/JSON 350 byte, gRPC 230 byte. gRPC nhỏ hơn SOAP 1 − 230/1400 ≈ 83,6% (slide ghi 83,5%); REST nhỏ hơn SOAP 75%.
- 1.000.000 GET/ngày × 10 KB = 10 GB. Cache trúng 85% thì chỉ 15% tới server gốc: 1,5 GB, tiết kiệm 8,5 GB.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| Resource, verb, status code | `list_orders`, `create_order`, `get_order`, `replace_order`, `delete_order` |
| HATEOAS | `links_for`, `transition` |
| JWT, 401 / 409 | `jwt_filter`, `verify_token`, `error` |
| OpenAPI 3.0 | `openapi.yaml`, `GET /api/v1/openapi.yaml` |
