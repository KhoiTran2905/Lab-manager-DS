"""
Lab 4 - Bầu chọn leader bằng thuật toán Bully.

- 5 tiến trình P1..P5, mỗi tiến trình là 1 process riêng của hệ điều hành, có UDP socket riêng (localhost).
- Leader gửi HEARTBEAT định kỳ. Nếu quá hạn không nghe thấy -> phát hiện leader chết.
- Bully: gửi ELECTION cho các tiến trình có ID lớn hơn.
    + Nếu có ai trả OK -> chờ COORDINATOR.
    + Nếu không ai trả lời (timeout) -> tự làm leader, broadcast COORDINATOR.
- Fault injection: kill process P5 (leader), sau đó hệ thống bầu ra P4.

Chạy:  python bully_election.py
"""
import multiprocessing as mp
import socket
import sys
import threading
import time

IDS = [1, 2, 3, 4, 5]
BASE_PORT = 9300
HEARTBEAT = 0.3
FAIL_TIMEOUT = 1.0
OK_TIMEOUT = 0.5


def log(text):
    print(text + "\n", end="", flush=True)     # ghi 1 lần: log của nhiều process không bị trộn giữa dòng


def port_of(pid):
    return BASE_PORT + pid


class Process:
    def __init__(self, pid, fail_timeout):
        self.pid = pid
        self.fail_timeout = fail_timeout
        self.leader = max(IDS)
        self.last_heartbeat = time.time()
        self.got_ok = threading.Event()
        self.in_election = False
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", port_of(pid)))
        self.sock.settimeout(0.1)

    def send(self, to, msg):
        self.sock.sendto(f"{msg}:{self.pid}".encode(), ("127.0.0.1", port_of(to)))

    def start_election(self):
        if self.in_election:
            return
        self.in_election = True
        higher = [p for p in IDS if p > self.pid]
        log(f"[P{self.pid}] Send ELECTION -> {', '.join(f'P{p}' for p in higher)}")
        self.got_ok.clear()
        for p in higher:
            self.send(p, "ELECTION")
        if not self.got_ok.wait(OK_TIMEOUT):
            log(f"[P{self.pid}] Timeout waiting for higher nodes -> NEW LEADER!")
            self.leader = self.pid
            others = [p for p in IDS if p != self.pid]
            log(f"[P{self.pid}] Broadcast COORDINATOR to {', '.join(f'P{p}' for p in others)}")
            for p in others:
                self.send(p, "COORDINATOR")
        self.in_election = False
        self.last_heartbeat = time.time()

    def on_message(self, kind, sender):
        if kind == "HEARTBEAT":
            self.last_heartbeat = time.time()
            if sender > self.pid:
                self.leader = sender        # lỡ mất gói COORDINATOR thì vẫn biết leader mới
        elif kind == "STATUS":              # main hỏi leader hiện tại
            self.send(sender, f"LEADER={self.leader}")
        elif kind == "ELECTION":
            log(f"[P{self.pid}] Recv ELECTION from P{sender} -> Reply OK")
            self.send(sender, "OK")
            threading.Thread(target=self.start_election, daemon=True).start()
        elif kind == "OK":
            self.got_ok.set()
        elif kind == "COORDINATOR":
            self.leader = sender
            self.last_heartbeat = time.time()
            log(f"[P{self.pid}] Accept P{sender} as leader")

    def run(self):
        last_sent = 0
        while True:
            # leader gửi heartbeat
            if self.leader == self.pid and time.time() - last_sent > HEARTBEAT:
                for p in IDS:
                    if p != self.pid:
                        self.send(p, "HEARTBEAT")
                last_sent = time.time()
            try:
                data, _ = self.sock.recvfrom(1024)
                kind, sender = data.decode().split(":")
                self.on_message(kind, int(sender))
            except (socket.timeout, ConnectionResetError):
                # Windows báo ConnectionResetError khi UDP gửi tới tiến trình đã chết -> bỏ qua
                pass
            # phát hiện leader chết
            if (self.leader != self.pid and not self.in_election
                    and time.time() - self.last_heartbeat > self.fail_timeout):
                log(f"[P{self.pid}] Timeout detected! Leader P{self.leader} không phản hồi. Initiating Election...")
                threading.Thread(target=self.start_election, daemon=True).start()
                self.last_heartbeat = time.time()


def run_process(pid, fail_timeout):
    Process(pid, fail_timeout).run()


def ask_leader(pid):
    """Hỏi process `pid` qua UDP xem nó đang công nhận ai. None = không trả lời (đã chết)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", port_of(0)))
        s.settimeout(0.5)
        try:
            s.sendto(b"STATUS:0", ("127.0.0.1", port_of(pid)))
            return int(s.recvfrom(1024)[0].decode().split(":")[0].split("=")[1])
        except OSError:
            return None


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)     # giữ đúng thứ tự dòng với log của process con
    # P2 có hạn chờ ngắn nhất nên phát hiện lỗi trước (giống trace mẫu);
    # các tiến trình khác vẫn tự phát hiện nếu P2 không làm gì
    procs = {pid: mp.Process(target=run_process, args=(pid, FAIL_TIMEOUT if pid == 2 else 2 * FAIL_TIMEOUT),
                             daemon=True) for pid in IDS}
    for pid in reversed(IDS):           # leader P5 lên trước để có heartbeat ngay
        procs[pid].start()
    for pid in IDS:
        while ask_leader(pid) is None:  # chờ process khởi động xong
            time.sleep(0.05)
    log("[SYSTEM] Hệ thống khởi động, leader = P5 | PID: "
        + ", ".join(f"P{pid}={p.pid}" for pid, p in procs.items()))
    time.sleep(1)

    procs[5].kill()
    procs[5].join()
    log("[SYSTEM] Active Leader P5 terminated.")
    time.sleep(3.5)

    print("\nKết quả:")
    leaders = {pid: ask_leader(pid) for pid in IDS}
    for pid, leader in leaders.items():
        print(f"  P{pid}: {'DEAD' if leader is None else f'leader = P{leader}'}")
    ok = leaders == {1: 4, 2: 4, 3: 4, 4: 4, 5: None}
    print(f"{'PASS' if ok else 'FAIL'}  Mọi tiến trình còn sống đều công nhận P4")
    if not ok:
        raise SystemExit(1)
