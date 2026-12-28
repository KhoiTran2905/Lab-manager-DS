# Lab 12 – Distributed File System: NFS / HDFS (`lab12/dfs_simulator.py`)

**Đề (slide 38–39):** 1 server (VFS / Metadata Manager) dùng socket và 3 client.
1. Sinh File Handle và bảng tra VFS.
2. Cache theo Close-to-Open consistency, kiểm tra lại bằng `mtime` khi hết TTL.
3. HDFS: nhân bản chunk 2x trên các thư mục DataNode giả lập.
4. In trace RPC.

**Kiến trúc:**
- **Server** (TCP port 9801) vừa là NFS server vừa là HDFS NameNode. Nó chỉ giữ **metadata** trong RAM:
  - bảng VFS: `path → inode`
  - inode: generation, mtime, size, danh sách chunk
  - chunk: nằm ở DataNode nào, CRC-32
- **DataNode** là một thư mục thật `lab12/datanodes/dn1..dn3`, mỗi chunk là một file. Mỗi DataNode có một thread gửi heartbeat.
- **Client** có kết nối TCP riêng và cache trong RAM.

**Phần NFS:**
- **File Handle** = băm của (Volume ID, Inode, Generation), ví dụ `0x2860A0`. Client coi nó là chuỗi mờ, không hiểu bên trong.
- **Stateless:** server không nhớ client nào đang mở file gì. RPC nào (`GETATTR`, `READ`, `WRITE`) cũng tự mang File Handle. Server crash rồi bật lại thì không có bảng "file đang mở" nào phải dựng lại.
- **Generation:** xóa file rồi tạo file mới, inode cũ được dùng lại nhưng generation tăng. Handle cũ vì thế không còn khớp, và server trả `ESTALE`. Nếu không có generation, client cầm handle cũ sẽ đọc nhầm sang file mới.
- **Cache phía client:**

  | Thao tác | Client làm gì |
  |---|---|
  | `OPEN` | **Luôn** gửi `GETATTR`. `mtime` khác bản cache thì bỏ cache, tải lại |
  | `READ` | Còn TTL: đọc cache, **không gửi RPC**. Hết TTL: `GETATTR` rồi so `mtime` |
  | `WRITE` | Chỉ ghi vào bộ đệm cục bộ |
  | `CLOSE` | Đẩy bộ đệm lên server |

- **Close-to-Open** nghĩa là: bên ghi `CLOSE` xong thì bên nào `OPEN` sau đó chắc chắn thấy bản mới. Ở giữa thì không bảo đảm.

**Phần HDFS:**
- File được cắt thành chunk 16 byte (HDFS thật là 128 MB; để nhỏ cho một câu văn cũng thành nhiều chunk).
- Mỗi chunk ghi vào 2 DataNode đang giữ ít chunk nhất.
- **Heartbeat:** DataNode nào im lặng quá 0,7 giây thì NameNode coi là chết, rồi chép các chunk bị thiếu từ bản còn sống sang DataNode khác cho đủ 2 bản.
- **CRC-32:** khi đọc, chunk nào sai checksum thì đọc bản còn lại và chép đè lên bản hỏng.

**Kịch bản và kết quả:**
1. `CLIENT_1` tạo file, ghi `v1`, close: 35 byte thành 3 chunk, mỗi chunk ở 2 DataNode. `CLIENT_2` lookup cùng path nhận **cùng handle**.
2. `CLIENT_2` ghi `v2` và close. `CLIENT_1` đọc ngay thì **vẫn ra `v1`** (TTL còn hạn, không hỏi server). Chờ hết TTL rồi đọc lại: `mtime` khác, bỏ cache, ra `v2`. Đây là điểm yếu NFS chấp nhận để đổi lấy tốc độ.
3. `CLIENT_3` ghi `v3` nhưng chưa close: `CLIENT_1` open vẫn thấy `v2`. `CLIENT_3` close, `CLIENT_1` open lại thì thấy `v3` ngay, không cần chờ TTL.
4. `CLIENT_2` xóa file rồi tạo lại cùng tên. `CLIENT_1` dùng handle cũ, nhận `ESTALE`, lookup lại và nhận handle mới.
5. `DataNode_2` chết: NameNode phát hiện mất heartbeat, chép Chunk 109 từ DataNode_1 sang DataNode_3.
6. Làm hỏng 1 byte của một chunk trên đĩa: CRC phát hiện, client vẫn đọc ra đúng nội dung.

```
[CLIENT_2] LOOKUP path='/docs/file.txt' -> Obtained FileHandle 0x2860A0.
[CLIENT_2] OPEN -> Fetched Attributes (mtime=17000011). Cached locally.
[SERVER] WRITE FileHandle 0x2860A0 by CLIENT_2 -> 24 bytes, 2 chunks x2 (mtime=17000026).
[CLIENT_1] READ -> 'v1: Hello distributed file systems!' (cache hit, TTL chưa hết, không gửi RPC nào).
[CLIENT_1] READ -> TTL expired -> Re-validated mtime (17000026 != 17000011). Local cache invalidated!
[SERVER] GETATTR FileHandle 0x2860A0 from CLIENT_1 -> ESTALE (stale file handle).
[HDFS_MASTER] DataNode_2 failed (no heartbeat for 0.7s)! 1 chunks under-replicated.
[HDFS_MASTER] Re-replicating Chunk 109: DataNode_1 -> DataNode_3 (2x restored).
[HDFS_MASTER] Checksum mismatch: Chunk 109 on DataNode_1 corrupted -> read from another replica and repaired.
```
Cuối chương trình tự kiểm tra 8 mục và cả 8 đều `PASS`. Số `mtime` và số chunk thay đổi nhẹ giữa các lần chạy.

**Lưu ý khi bảo vệ:**
- **Bài này ghép hai mô hình vào một server** vì đề yêu cầu cả hai. NFS thật cho ghi đè ngẫu nhiên; HDFS thật chỉ ghi một lần rồi đọc nhiều lần (WORM) và client đọc dữ liệu **thẳng** từ DataNode. Ở đây server đứng giữa đọc/ghi chunk giúp client, và mỗi lần `WRITE` thay toàn bộ file.
- Các mốc thời gian được rút ngắn cho demo chạy nhanh:

  | Tham số | Trong lab | Hệ thật (theo slide) |
  |---|---|---|
  | TTL của attribute cache | 1 s | 3–60 s |
  | Chu kỳ heartbeat | 0,2 s | 3 s |
  | Coi DataNode là chết sau | 0,7 s | 10 phút |
  | Kích thước chunk | 16 byte | 128 MB |

- `mtime` là đồng hồ logic của server (luôn tăng), nên không phụ thuộc đồng hồ của client.
- Hai client cùng ghi một file thì ai close sau sẽ thắng (last-close-wins). Slide 8 cũng nói kết quả ghi đồng thời trong NFS là không xác định.
- Metadata chỉ nằm trong RAM. HDFS thật có edit log và FSImage để NameNode khởi động lại không mất metadata.
- Với 3 DataNode và nhân bản 2x, hệ chịu được **một** DataNode chết. Chết thêm một cái nữa thì không còn chỗ để nhân bản.

**Bài tập số (slide 36):**
- 1000 lần đọc 1 KB qua WAN có RTT 10 ms: NFS gửi 1000 RPC `READ`, mất 1000 × 10 ms = 10 giây. AFS tải cả file bằng 1 RPC `FETCH`, mất 10 ms. Nhanh hơn 1000 lần.
- File 1 TB (1.000.000 MB), block 128 MB, nhân bản 3x: ceil(1.000.000 / 128) = 7813 block. Dung lượng chiếm khoảng 3 TB.
  - Slide ghi `7.813 × 128 × 3 = 2.999.999 MB`, nhưng phép nhân đó thật ra bằng 3.000.192 MB.
  - Con số đúng hơn là 1.000.000 × 3 = 3.000.000 MB, vì block cuối chỉ chứa 64 MB và HDFS không chiếm đủ 128 MB cho block chưa đầy.

**Đối chiếu với rubric:**

| Tiêu chí | Ở đâu trong code |
|---|---|
| File handle, VFS | `Server.make_handle`, `resolve`, bảng `vfs` |
| Close-to-Open, TTL | `Client.open`, `read`, `revalidate` |
| Chunk 2x, khôi phục | `Server.store`, `re_replicate`, `read_chunk` |
