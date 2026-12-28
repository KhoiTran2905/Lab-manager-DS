"""
Lab 5 - Two-Phase Commit (2PC) Simulator.

- 1 Coordinator + 3 Participant, mỗi Participant là 1 process riêng chạy TCP socket server.
  "Crash" là process thoát đột ngột (os._exit); "reboot" là mở process mới, chỉ còn lại file WAL.
- Stable storage: mỗi bên ghi WAL (write-ahead log) vào file logs/<tên>.log,
  ghi + flush + fsync TRƯỚC khi gửi trả lời.
- Kịch bản:
    Tx 101: P3 bị xung đột khóa -> VOTE_ABORT -> GLOBAL_ABORT.
    Tx 102: mọi người VOTE_COMMIT, nhưng P2 "crash" ngay sau khi vote
            (chưa nhận quyết định). P2 khởi động lại, đọc WAL, thấy đang
            ở trạng thái READY -> hỏi Coordinator kết quả -> COMMIT.
    Tx 103: P2 crash rồi khôi phục khi Coordinator CÒN ĐANG thu phiếu (P3 vote chậm).
            Chưa có quyết định nên P2 bị BLOCK: phải chờ, không được tự abort.

Chạy:  python two_phase_commit.py
"""
import json
import multiprocessing as mp
import os
import socket
import socketserver
import sys
import threading
import time

HOST = "127.0.0.1"
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
COORD_PORT = 9400
SLOW_VOTE = 3.0         # giây; phải nhỏ hơn timeout của rpc


def say(text):
    print(text + "\n", end="", flush=True)     # ghi 1 lần: log của nhiều process không bị trộn giữa dòng


def rpc(port, msg, timeout=5):
    with socket.create_connection((HOST, port), timeout=timeout) as s:
        s.sendall((json.dumps(msg) + "\n").encode())
        return json.loads(s.makefile().readline())


class WAL:
    def __init__(self, name):
        self.path = os.path.join(LOG_DIR, f"{name}.log")

    def append(self, record):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(record + "\n")
            f.flush()
            os.fsync(f.fileno())

    def records(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as f:
            return [line.split() for line in f if line.strip()]


def serve(port, handler_fn):
    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            msg = json.loads(self.rfile.readline())
            reply = handler_fn(msg)
            if reply is not None:
                self.wfile.write((json.dumps(reply) + "\n").encode())

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer((HOST, port), Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class Participant:
    def __init__(self, name, port, locked=(), crash_after_vote=None, slow_tx=None):
        self.name, self.port = name, port
        self.wal = WAL(name)
        self.locked = locked         # tài nguyên đang bị khóa bởi giao dịch khác
        self.crash_after_vote = crash_after_vote  # tx_id để giả lập crash
        self.slow_tx = slow_tx        # tx_id mà participant này vote chậm

    def start(self):
        serve(self.port, self.handle)

    def crash(self):
        say(f"[{self.name}] *** CRASH ***")
        os._exit(1)             # chết ngay, mất sạch RAM; chỉ còn WAL trên đĩa

    def handle(self, msg):
        tx, kind = msg["tx"], msg["type"]
        if kind == "VOTE_REQUEST":
            if tx == self.slow_tx:
                time.sleep(SLOW_VOTE)
            if msg["item"] in self.locked:
                self.wal.append(f"VOTE_ABORT {tx}")
                say(f"[{self.name}] Lock Conflict! -> Log VOTE_ABORT -> Reply VOTE_ABORT")
                return {"vote": "VOTE_ABORT"}
            self.wal.append(f"VOTE_COMMIT {tx}")       # trạng thái READY
            say(f"[{self.name}] Log VOTE_COMMIT -> Reply VOTE_COMMIT")
            if self.crash_after_vote == tx:
                threading.Timer(0.05, self.crash).start()
            return {"vote": "VOTE_COMMIT"}
        if kind in ("GLOBAL_COMMIT", "GLOBAL_ABORT"):
            if [kind, str(tx)] not in self.wal.records():   # đã biết kết quả lúc khôi phục -> chỉ ACK lại
                self.wal.append(f"{kind} {tx}")
            action = "Commit" if kind == "GLOBAL_COMMIT" else "Rollback"
            say(f"[{self.name}] Recv {kind} -> {action} -> Reply ACK")
            return {"ack": True}

    def recover(self):
        """Khởi động lại: đọc WAL để biết giao dịch nào còn dở dang."""
        say(f"[{self.name}] Reboot -> đọc WAL {os.path.basename(self.wal.path)}")
        state = {}
        for rec, tx in self.wal.records():
            state[tx] = rec
        for tx, rec in state.items():
            if rec == "VOTE_COMMIT":   # READY nhưng chưa biết kết quả -> hỏi coordinator
                decision = self.ask_decision(tx)
                self.wal.append(f"{decision} {tx}")
                say(f"[{self.name}] Tx {tx} đang READY -> hỏi COORD -> {decision} -> hoàn tất")
            else:
                say(f"[{self.name}] Tx {tx} đã kết thúc ({rec}), không cần làm gì")
        self.start()

    def ask_decision(self, tx):
        """Đã VOTE_COMMIT thì không được tự quyết: hỏi tới khi coordinator có kết quả (điểm blocking của 2PC)."""
        blocked = False
        while True:
            try:
                decision = rpc(COORD_PORT, {"type": "DECISION_REQUEST", "tx": tx})["decision"]
            except OSError:
                decision = None         # coordinator không trả lời: vẫn phải chờ
            if decision:
                return decision
            if not blocked:
                say(f"[{self.name}] Tx {tx} đang READY, COORD chưa có quyết định -> BLOCKED, chờ...")
                blocked = True
            time.sleep(0.1)


def run_participant(config, reboot, ready):
    p = Participant(**config)
    if reboot:
        p.recover()
    else:
        p.start()
    ready.set()
    threading.Event().wait()        # giữ process sống tới khi bị kill hoặc crash


def launch(i, reboot=False, **config):
    """Mở process cho P<i>. Trả về (process, event báo đã sẵn sàng nhận request)."""
    ready = mp.Event()
    proc = mp.Process(target=run_participant, daemon=True,
                      args=(dict(config, name=f"P{i}", port=COORD_PORT + i), reboot, ready))
    proc.start()
    return proc, ready


class Coordinator:
    def __init__(self, participants):
        self.parts = participants       # {tên: port}
        self.wal = WAL("coordinator")
        self.voting = set()     # giao dịch đang thu phiếu, chưa có quyết định
        serve(COORD_PORT, self.handle)

    def handle(self, msg):
        if msg["type"] == "DECISION_REQUEST":
            # Xem `voting` TRƯỚC khi đọc WAL: nếu quyết định được ghi xen vào giữa thì WAL đã có nó
            # Đang thu phiếu -> None (hãy chờ); không còn dấu vết gì -> presumed abort
            decision = None if msg["tx"] in self.voting else "GLOBAL_ABORT"
            for rec, tx in self.wal.records():
                if tx == msg["tx"] and rec in ("GLOBAL_COMMIT", "GLOBAL_ABORT"):
                    decision = rec
            return {"decision": decision}

    def multicast(self, msg):
        replies = {}
        for name, port in self.parts.items():
            try:
                replies[name] = rpc(port, msg)
            except OSError:
                replies[name] = None   # không trả lời
        return replies

    def execute(self, tx, item):
        self.voting.add(str(tx))
        self.wal.append(f"START_2PC {tx}")
        say(f"[COORD] Tx {tx} Started -> Log START_2PC")
        say("[COORD] Multicast VOTE_REQUEST")
        votes = self.multicast({"type": "VOTE_REQUEST", "tx": tx, "item": item})
        if all(v and v["vote"] == "VOTE_COMMIT" for v in votes.values()):
            decision = "GLOBAL_COMMIT"
        else:
            decision = "GLOBAL_ABORT"
            say("[COORD] Recv VOTE_ABORT -> Log GLOBAL_ABORT")
        self.wal.append(f"{decision} {tx}")
        self.voting.discard(str(tx))
        say(f"[COORD] Multicast {decision}")
        time.sleep(0.2)
        acks = self.multicast({"type": decision, "tx": tx})
        missing = [n for n, a in acks.items() if a is None]
        if missing:
            say(f"[COORD] Không nhận ACK từ {missing} (sẽ tự phục hồi từ WAL)")
        result = "Committed" if decision == "GLOBAL_COMMIT" else "Aborted"
        say(f"[SYSTEM] Tx {tx} {result}.")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)     # giữ đúng thứ tự dòng với log của process con
    os.makedirs(LOG_DIR, exist_ok=True)
    for f in os.listdir(LOG_DIR):
        os.remove(os.path.join(LOG_DIR, f))

    coord = Coordinator({f"P{i}": COORD_PORT + i for i in (1, 2, 3)})
    # Lỗi được cài sẵn khi mở process: P3 kẹt khóa account_A và vote chậm ở Tx 103, P2 crash ở Tx 102
    started = [launch(1), launch(2, crash_after_vote=102), launch(3, locked=("account_A",), slow_tx=103)]
    if not all(ready.wait(20) for _, ready in started):
        raise SystemExit("Participant không khởi động được")
    p2 = started[1][0]

    print("===== Tx 101: P3 xung đột khóa =====")
    coord.execute(101, "account_A")

    print("\n===== Tx 102: P2 crash sau khi vote =====")
    coord.execute(102, "account_B")

    print("\n===== Khôi phục P2 từ WAL =====")
    p2.join()                   # process cũ đã chết hẳn
    p2, ready = launch(2, reboot=True, crash_after_vote=103)
    ready.wait(20)

    print("\n===== Tx 103: P2 khôi phục khi COORD còn đang thu phiếu -> BLOCKED =====")
    tx103 = threading.Thread(target=coord.execute, args=(103, "account_C"))
    tx103.start()
    p2.join()                   # P2 đã vote và crash, P3 vẫn chưa vote
    p2, ready = launch(2, reboot=True)
    tx103.join()
    ready.wait(20)              # P2 ghi xong quyết định vào WAL

    print("\nNội dung WAL:")
    outcomes = {}               # tx -> tập quyết định thấy trong mọi WAL
    for name in ("coordinator", "P1", "P2", "P3"):
        records = WAL(name).records()
        print(f"  {name:12s}: {[' '.join(r) for r in records]}")
        for tx in ("101", "102", "103"):
            final = {rec for rec, t in records if t == tx and rec.startswith("GLOBAL_")}
            outcomes.setdefault(tx, []).append(final)

    want = {"101": {"GLOBAL_ABORT"}, "102": {"GLOBAL_COMMIT"}, "103": {"GLOBAL_COMMIT"}}
    ok = all(final == want[tx] for tx, finals in outcomes.items() for final in finals)
    print(f"\n{'PASS' if ok else 'FAIL'}  Mỗi giao dịch có đúng 1 kết quả, giống nhau ở cả 4 WAL")
    if not ok:
        raise SystemExit(1)
