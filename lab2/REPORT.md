# Lab 2 – Communication & Naming (RPC + DHT)

Chạy: `python lab2/mini_dht.py`

## RPC: từ lời gọi hàm tới gói tin
```
CLIENT                                              SERVER (Node 42)
stub.get(name="alice")
  marshal -> {"method":"get","params":{...}}  --TCP-->  skeleton: unmarshal
                                                        gọi hàm thật Node.get("alice")
  unmarshal <- {"result":"127.0.0.1:9200"}   <--TCP--   marshal kết quả
```
- **`Stub`** (client): mỗi hàm trông như hàm cục bộ, bên trong đóng gói tên hàm và tham số thành JSON rồi gửi qua TCP.
- **`serve`** (server skeleton): mở gói, chỉ gọi hàm có trong danh sách đã đăng ký, đóng gói kết quả hoặc lỗi.
- Lỗi ở server được gửi về và thành `RpcError` ở client. Lỗi mạng là `OSError`. Người gọi phân biệt được hai loại.

## Naming: tìm theo tên, không theo địa chỉ
- 10 node có ID trên vòng 0..63. Tên được băm ra số, lưu ở node đầu tiên có ID ≥ số đó (`successor`).
- `finger[i] = successor(n + 2^i)` cho phép nhảy xa, nên tra cứu mất khoảng O(log N) bước.
- Tra cứu **đệ quy**: node đang giữ câu hỏi tự hỏi tiếp node gần đích hơn, rồi trả kết quả ngược về.

## Trace: tra tên `alice` (hash = 40)
```
[CLIENT stub] CALL find_successor(key=40, hops=0) -> marshal 63 byte -> :9100
[Node 1 skeleton] unmarshal -> gọi find_successor()
[Node 1 stub] CALL find_successor(key=40, hops=1) -> marshal 63 byte -> :9105
[Node 38 skeleton] unmarshal -> gọi find_successor()
[CLIENT stub] RETURN find_successor <- unmarshal {'id': 42, 'port': 9106, 'hops': 2}
[CLIENT stub] CALL get(name='alice') -> marshal 47 byte -> :9106
[CLIENT stub] RETURN get <- unmarshal '127.0.0.1:9200'
```

## Quan sát
- Alice đổi port 9200 → 9201: chỉ cần đăng ký lại, client vẫn gửi được bằng tên cũ.
- Tên chưa đăng ký cho `LookupError`; gọi hàm không tồn tại cho `RpcError`.
- Tự kiểm tra: 10 node × 64 khóa = 640 lượt tra, sai 0, nhiều nhất 4 bước.

## Hạn chế
- Finger table tính sẵn từ danh sách node, không có `join` / `stabilize`, nên chưa xử lý node vào hoặc ra.
- Mỗi tên chỉ lưu ở một node: node đó chết thì mất tên.
- RPC không tự gửi lại khi mất kết nối.
