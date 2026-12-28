"""
Lab 6 - Quorum-Based Key-Value Store (luật bỏ phiếu Gifford).

N = 5 bản sao, mỗi lần ghi gửi tới NW bản sao, mỗi lần đọc hỏi NR bản sao và lấy version lớn nhất.

  Luật 1: NR + NW > N   -> quorum đọc luôn giao quorum ghi, nên đọc luôn thấy bản mới nhất
  Luật 2: NW > N / 2    -> hai quorum ghi luôn giao nhau, nên không có 2 lần ghi trùng version

Cấu hình sai luật bị từ chối (ValueError). Chỉ demo mới dùng enforce=False để thấy hậu quả.

Chạy:  python quorum.py
"""
import random

N = 5


def violations(nr, nw, n=N):
    """Danh sách các luật bị vi phạm (rỗng = cấu hình hợp lệ)."""
    bad = []
    if not (1 <= nr <= n and 1 <= nw <= n):
        bad.append(f"NR, NW phải nằm trong 1..{n}")
    if nr + nw <= n:
        bad.append(f"Luật 1: NR+NW = {nr + nw} <= N = {n}")
    if 2 * nw <= n:
        bad.append(f"Luật 2: NW = {nw} <= N/2 = {n / 2}")
    return bad


class Unavailable(Exception):
    """Không đủ bản sao còn sống để lập quorum."""


class Replica:
    def __init__(self, rid):
        self.rid = rid
        self.up = True
        self.store = {}         # key -> (version, value)


class QuorumStore:
    def __init__(self, nr, nw, enforce=True, seed=1):
        bad = violations(nr, nw)
        if bad and enforce:
            raise ValueError("; ".join(bad))
        self.nr, self.nw = nr, nw
        self.replicas = [Replica(i) for i in range(1, N + 1)]
        self.rng = random.Random(seed)
        self.contacted = 0      # tổng số bản sao đã liên lạc = chi phí

    def crash(self, count):
        for r in self.replicas[:count]:
            r.up = False

    def pick(self, k):
        alive = [r for r in self.replicas if r.up]
        if len(alive) < k:
            raise Unavailable(f"cần {k} bản sao, chỉ còn {len(alive)}")
        self.contacted += k
        return self.rng.sample(alive, k)

    def write(self, key, value):
        quorum = self.pick(self.nw)
        version = max(r.store.get(key, (0, None))[0] for r in quorum) + 1
        for r in quorum:
            r.store[key] = (version, value)
        return version, [r.rid for r in quorum]

    def read(self, key):
        quorum = self.pick(self.nr)
        version, value = max((r.store.get(key, (0, None)) for r in quorum), key=lambda e: e[0])
        return value, version, [r.rid for r in quorum]


def demo_validator():
    print("===== 1. Kiểm tra bất đẳng thức quorum (N = 5) =====")
    cases = [(1, 5, True), (2, 4, True), (3, 3, True), (2, 2, False), (2, 3, False), (4, 2, False), (5, 1, False)]
    ok = True
    for nr, nw, want in cases:
        try:
            QuorumStore(nr, nw)
            accepted, note = True, "hợp lệ"
        except ValueError as e:
            accepted, note = False, str(e)
        ok &= accepted == want
        print(f"  NR={nr} NW={nw} -> {'ACCEPT' if accepted else 'REJECT'} | {note}")
    return ok


def demo_trace():
    print("\n===== 2. Trace đọc / ghi, cấu hình cân bằng NR=3, NW=3 =====")
    store = QuorumStore(3, 3)
    for value in ("v1", "v2"):
        version, ids = store.write("x", value)
        print(f"  WRITE x={value!r} (Ver {version}) -> bản sao {ids}")
    fresh = True
    for _ in range(3):
        value, version, ids = store.read("x")
        fresh &= value == "v2"
        print(f"  READ  x <- bản sao {ids} -> {value!r} (Ver {version})")
    return fresh


def run_workload(nr, nw, reads, writes):
    """Trộn ngẫu nhiên đọc và ghi. Trả về (số bản sao phải liên lạc, số lần đọc ra dữ liệu cũ)."""
    store = QuorumStore(nr, nw)
    store.write("x", 0)
    store.contacted = 0
    ops = ["R"] * reads + ["W"] * writes
    random.Random(6).shuffle(ops)
    latest = stale = 0
    for op in ops:
        if op == "W":
            latest += 1
            store.write("x", latest)
        elif store.read("x")[0] != latest:
            stale += 1
    return store.contacted, stale


def demo_workloads():
    print("\n===== 3. Chi phí theo loại tải (số bản sao phải liên lạc cho 100 thao tác) =====")
    print("  Cấu hình                    | read-heavy (90R/10W) | write-heavy (10R/90W) | đọc cũ")
    cost = {}
    stale_total = 0
    for name, nr, nw in (("Đọc rẻ (ROWA)  NR=1 NW=5", 1, 5), ("Trung gian     NR=2 NW=4", 2, 4),
                         ("Cân bằng       NR=3 NW=3", 3, 3)):
        rh, s1 = run_workload(nr, nw, 90, 10)
        wh, s2 = run_workload(nr, nw, 10, 90)
        cost[nr] = (rh, wh)
        stale_total += s1 + s2
        print(f"  {name:27s} | {rh:20d} | {wh:21d} | {s1 + s2}")
    print("  => Tải nhiều đọc: NR=1/NW=5 rẻ nhất. Tải nhiều ghi: NR=3/NW=3 rẻ nhất,")
    print("     vì Luật 2 không cho NW nhỏ hơn 3 (NR=4/NW=2 và NR=5/NW=1 đã bị từ chối ở phần 1).")
    return stale_total == 0 and cost[1][0] < cost[3][0] and cost[3][1] < cost[1][1]


def demo_crashes():
    print("\n===== 4. Chịu lỗi: tắt dần từng bản sao rồi thử đọc / ghi =====")
    ok = True
    for nr, nw in ((1, 5), (2, 4), (3, 3)):
        cells = []
        for dead in range(N):
            store = QuorumStore(nr, nw)
            store.write("x", "cu")
            store.write("x", "moi")
            store.crash(dead)
            try:
                can_read = store.read("x")[0] == "moi"
            except Unavailable:
                can_read = False
            try:
                store.write("x", "sau crash")
                can_write = True
            except Unavailable:
                can_write = False
            ok &= can_read == (dead <= N - nr) and can_write == (dead <= N - nw)
            cells.append(f"{dead} chết: {'R' if can_read else '-'}{'W' if can_write else '-'}")
        print(f"  NR={nr} NW={nw} | " + " | ".join(cells) + f" | đọc chịu {N - nr}, ghi chịu {N - nw} lỗi")
    return ok


def demo_invalid():
    print("\n===== 5. Hậu quả khi bỏ qua luật (enforce=False) =====")
    store = QuorumStore(2, 2, enforce=False)
    store.write("x", "cu")
    store.write("x", "moi")
    stale = sum(store.read("x")[0] != "moi" for _ in range(100))
    print(f"  NR=2 NW=2 (sai Luật 1): {stale}/100 lần đọc ra dữ liệu CŨ")

    store = QuorumStore(4, 2, enforce=False)
    a, b = store.replicas[:2], store.replicas[2:4]
    clash = []
    for group, value in ((a, "A"), (b, "B")):       # 2 quorum ghi rời nhau: không bên nào thấy bên kia
        store.pick = lambda k, group=group: group
        clash.append(store.write("x", value)[0])
    print(f"  NR=4 NW=2 (sai Luật 2): bản sao 1,2 giữ 'A' Ver {clash[0]}, bản sao 3,4 giữ 'B' Ver {clash[1]} "
          f"-> trùng version, không biết bản nào mới")
    return stale > 0 and clash[0] == clash[1]


if __name__ == "__main__":
    results = [("Validator nhận / từ chối đúng cấu hình", demo_validator()),
               ("Đọc luôn thấy bản mới nhất", demo_trace()),
               ("Tải đọc / ghi: chi phí đúng dự đoán, không đọc cũ", demo_workloads()),
               ("Chịu lỗi đúng N-NR (đọc) và N-NW (ghi)", demo_crashes()),
               ("Sai luật thì gặp lỗi thật", demo_invalid())]
    print("\n===== Tổng kết =====")
    for name, good in results:
        print(f"  {'PASS' if good else 'FAIL'}  {name}")
    if not all(good for _, good in results):
        raise SystemExit(1)
