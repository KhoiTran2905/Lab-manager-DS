"""
Lab 2 - Communication & Naming: RPC stub + Mini DHT registry (Chord đơn giản).

- RPC: người gọi dùng Stub như gọi hàm thường. Stub đóng gói (marshal) tên hàm + tham số
  thành JSON, gửi qua TCP; Skeleton ở server mở gói (unmarshal), gọi hàm thật, gửi kết quả về.

- Mỗi node là một TCP socket server (thread) trên localhost.
- ID không gian m = 6 bit (0..63). Mỗi node có finger table m dòng:
      finger[i] = successor(n + 2^i)
  -> tra cứu chỉ mất O(log N) bước nhảy.
- Registry: tên (vd "alice") -> địa chỉ thật (host:port), lưu ở node
  successor(hash(tên)). Khi địa chỉ đổi, chỉ cần đăng ký lại; client
  vẫn tìm được bằng tên (flat naming không phụ thuộc IP).

Chạy:  python mini_dht.py
"""
import contextlib
import hashlib
import io
import json
import socket
import socketserver
import threading

M = 6
RING = 2 ** M
HOST = "127.0.0.1"


def h(key):
    return int(hashlib.sha1(key.encode()).hexdigest(), 16) % RING


def between(x, a, b):
    """x thuộc (a, b] trên vòng tròn."""
    if a < b:
        return a < x <= b
    return x > a or x <= b


# ---------------- RPC: marshal / stub / skeleton ----------------
class RpcError(Exception):
    """Lỗi do phía server báo về (khác với lỗi mạng OSError)."""


def marshal(obj):
    return (json.dumps(obj, ensure_ascii=False) + "\n").encode()


def unmarshal(line):
    return json.loads(line)


class Stub:
    """Client stub: mỗi hàm ở đây trông như hàm cục bộ nhưng chạy ở server tại `port`."""

    def __init__(self, port, caller):
        self.port, self.caller = port, caller

    def _call(self, method, **params):
        args = ", ".join(f"{k}={v!r}" for k, v in params.items())
        data = marshal({"method": method, "params": params})
        print(f"  [{self.caller} stub] CALL {method}({args}) -> marshal {len(data)} byte -> :{self.port}")
        with socket.create_connection((HOST, self.port), timeout=2) as s:
            s.sendall(data)
            reply = unmarshal(s.makefile(encoding="utf-8").readline())
        if "error" in reply:
            print(f"  [{self.caller} stub] ERROR {method} <- {reply['error']}")
            raise RpcError(reply["error"])
        print(f"  [{self.caller} stub] RETURN {method} <- unmarshal {reply['result']!r}")
        return reply["result"]

    def find_successor(self, key, hops=0):
        return self._call("find_successor", key=key, hops=hops)

    def put(self, name, addr):
        return self._call("put", name=name, addr=addr)

    def get(self, name):
        return self._call("get", name=name)

    def message(self, text):
        return self._call("message", text=text)


def serve(port, who, procedures):
    """Server skeleton: chỉ gọi được các hàm có trong `procedures` {tên: hàm}."""
    class Skeleton(socketserver.StreamRequestHandler):
        def handle(self):
            try:
                req = unmarshal(self.rfile.readline())
                method, params = req["method"], req["params"]
                if method not in procedures:
                    raise RpcError(f"không có hàm {method!r}")
                print(f"  [{who} skeleton] unmarshal -> gọi {method}()")
                reply = {"result": procedures[method](**params)}
            except Exception as e:      # mọi lỗi phải về tới người gọi, không để họ chờ tới timeout
                reply = {"error": f"{type(e).__name__}: {e}"}
            self.wfile.write(marshal(reply))

    srv = socketserver.ThreadingTCPServer((HOST, port), Skeleton)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# ---------------- DHT ----------------
class Node:
    def __init__(self, node_id, port):
        self.id = node_id
        self.port = port
        self.fingers = []      # [(start, succ_id, succ_port)]
        self.store = {}        # tên -> địa chỉ

    def successor(self):
        return self.fingers[0][1], self.fingers[0][2]

    def build_fingers(self, ring):
        """ring: danh sách (id, port) đã sắp xếp. Bản đơn giản: tính trực tiếp."""
        self.fingers = []
        for i in range(M):
            start = (self.id + 2 ** i) % RING
            succ = next(((nid, p) for nid, p in ring if nid >= start), ring[0])
            self.fingers.append((start, succ[0], succ[1]))

    def closest_preceding(self, key):
        for _, fid, fport in reversed(self.fingers):
            if between(fid, self.id, key) and fid != key:
                return fid, fport
        return self.successor()

    # ----- các hàm gọi được từ xa -----
    def find_successor(self, key, hops):
        sid, sport = self.successor()
        if between(key, self.id, sid):
            return {"id": sid, "port": sport, "hops": hops + 1}
        nid, nport = self.closest_preceding(key)
        if nid == self.id:
            return {"id": sid, "port": sport, "hops": hops + 1}
        return Stub(nport, f"Node {self.id}").find_successor(key, hops + 1)    # đệ quy sang node gần hơn

    def put(self, name, addr):
        self.store[name] = addr
        return True

    def get(self, name):
        return self.store.get(name)

    def start(self):
        self.server = serve(self.port, f"Node {self.id}",
                            {"find_successor": self.find_successor, "put": self.put, "get": self.get})

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


class Client:
    def __init__(self, entry_port):
        self.entry = entry_port

    def lookup_node(self, name):
        return Stub(self.entry, "CLIENT").find_successor(h(name))

    def register(self, name, addr):
        r = self.lookup_node(name)
        Stub(r["port"], "CLIENT").put(name, addr)
        print(f"[CLIENT] register {name} (hash={h(name)}) -> {addr} lưu ở Node {r['id']} ({r['hops']} hops)")

    def resolve(self, name):
        r = self.lookup_node(name)
        addr = Stub(r["port"], "CLIENT").get(name)
        if addr is None:
            raise LookupError(f"chưa ai đăng ký tên {name!r}")
        print(f"[CLIENT] resolve {name} -> {addr} (qua Node {r['id']}, {r['hops']} hops)")
        return addr

    def send(self, name, text):
        addr = self.resolve(name)
        port = int(addr.split(":")[1])
        Stub(port, "CLIENT").message(text)


def start_service(name, port):
    """Một dịch vụ người dùng (vd "alice") lắng nghe tin nhắn tại port riêng."""
    def message(text):
        print(f"    [{name}@{port}] nhận tin: {text!r}")
        return True

    return serve(port, name, {"message": message})


def main():
    ids = [1, 8, 14, 21, 32, 38, 42, 48, 51, 56]
    nodes = [Node(nid, 9100 + i) for i, nid in enumerate(ids)]
    ring = sorted((n.id, n.port) for n in nodes)
    for n in nodes:
        n.build_fingers(ring)
        n.start()
    print(f"DHT gồm {len(nodes)} node: {ids}")

    print("Finger table của Node 8:")
    for start, fid, _ in nodes[1].fingers:
        print(f"   start={start:2d} -> Node {fid}")

    c = Client(entry_port=nodes[0].port)

    print("\n===== 1. Đăng ký tên, phân giải tên, gửi tin (trace từng lời gọi RPC) =====")
    alice = start_service("alice", 9200)
    c.register("alice", f"{HOST}:9200")
    c.send("alice", "Xin chào Alice!")

    # Mô phỏng địa chỉ của alice thay đổi (vd đổi mạng -> đổi IP/port)
    print("\n===== 2. Dịch vụ đổi địa chỉ, tên giữ nguyên =====")
    print("[SYSTEM] alice đổi địa chỉ 9200 -> 9201")
    alice.shutdown()
    alice.server_close()
    start_service("alice", 9201)
    c.register("alice", f"{HOST}:9201")
    c.send("alice", "Vẫn tìm được bạn bằng tên!")

    print("\n===== 3. Lỗi: tên chưa đăng ký, hàm không tồn tại =====")
    try:
        c.resolve("bob")
    except LookupError as e:
        print(f"[CLIENT] LookupError: {e}")
    try:
        Stub(nodes[0].port, "CLIENT").message("node DHT không có hàm này")
    except RpcError as e:
        print(f"[CLIENT] RpcError: {e}")

    print("\n===== 4. Kiểm tra: mọi node tra mọi khóa đều ra đúng successor =====")
    wrong = most = 0
    with contextlib.redirect_stdout(io.StringIO()):         # 640 lượt tra, không in trace
        for n in nodes:
            for key in range(RING):
                got = Stub(n.port, "TEST").find_successor(key)
                wrong += got["id"] != next((i for i in ids if i >= key), ids[0])
                most = max(most, got["hops"])
    print(f"{'PASS' if wrong == 0 else 'FAIL'}  {len(nodes) * RING} lượt tra, sai {wrong}, nhiều nhất {most} bước")
    if wrong:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
