# Lab 6 – Quorum-Based Key-Value Store (Gifford)

Chạy: `python lab6/quorum.py`

## Hai luật
| Luật | Bảo đảm | Vi phạm thì sao (phần 5 của demo) |
|---|---|---|
| NR + NW > N | Quorum đọc luôn chứa ít nhất một bản sao mới nhất | NR=2, NW=2: 36/100 lần đọc ra dữ liệu cũ |
| NW > N/2 | Hai quorum ghi luôn giao nhau | NR=4, NW=2: hai giá trị khác nhau cùng Ver 1 |

`QuorumStore` **từ chối** cấu hình sai luật bằng `ValueError`. Chỉ phần 5 dùng `enforce=False` để cho thấy hậu quả.

## Đánh đổi (N = 5)
Chi phí là số bản sao phải liên lạc cho 100 thao tác.

| Cấu hình | 90% đọc | 90% ghi | Đọc chịu lỗi | Ghi chịu lỗi | Hợp với |
|---|---|---|---|---|---|
| NR=1, NW=5 (ROWA) | **140** | 460 | 4 | 0 | Đọc rất nhiều, hiếm khi ghi |
| NR=2, NW=4 | 220 | 380 | 3 | 1 | Đọc nhiều, vẫn cần ghi khi có 1 máy chết |
| NR=3, NW=3 | 300 | **300** | 2 | 2 | Ghi nhiều, hoặc cần chịu lỗi đều |

- Đọc chịu được N − NR máy chết, ghi chịu được N − NW.
- ROWA đọc rẻ nhất, nhưng **một** máy chết là không ghi được nữa.
- Với N = 5, cấu hình ghi rẻ nhất hợp lệ là NW = 3. NW = 1 hoặc 2 vi phạm luật 2.

## Hạn chế
- Bản sao là object trong bộ nhớ, không qua mạng. Lab 8 làm quorum trên TCP socket.
- Không có hai client ghi xen kẽ nhau. Lab 8 xử lý trường hợp này bằng ID client.
