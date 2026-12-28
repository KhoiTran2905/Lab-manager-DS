"""
Lab 9 - Secure RPC & KDC Authentication Proxy Simulator.

Đề (Slide 39-40, Lect09): 3 process riêng của hệ điều hành, giao tiếp qua socket:
  KDC (cấp khóa phiên), Client (Alice), Resource Server (Bob).
  1. KDC: giao thức Needham-Schroeder (khóa đối xứng):
       (1) A -> KDC : A, B, R_A1
       (2) KDC -> A : E_KA( R_A1, B, K_AB, Ticket )   với Ticket = E_KB( A, K_AB )
       (3) A -> B   : Ticket, E_KAB( R_A2 )
       (4) B -> A   : E_KAB( R_A2 - 1, R_B )
       (5) A -> B   : E_KAB( R_B - 1 )
  2. RPC mã hóa bằng AES-CBC với khóa phiên K_AB.
  3. Mỗi message có HMAC-SHA256 để phát hiện bị sửa.
  4. Mỗi RPC có nonce; server nhớ nonce đã dùng -> gói tin bị gửi lại (replay) bị từ chối.
     Response mang lại đúng nonce của request; client kiểm tra -> response cũ bị phát lại cũng bị từ chối.
     Mỗi gói còn ghi chiều đi ("req" / "resp") -> không phản chiếu được request thành response.

Mỗi "khóa" là 32 byte; từ đó tách ra khóa AES và khóa HMAC riêng.
Cần: pip install cryptography

Chạy:  python secure_rpc.py
"""
import base64
import hashlib
import hmac
import json
import multiprocessing as mp
import os
import secrets
import socket
import socketserver
import sys

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HOST = "127.0.0.1"
KDC_PORT, BOB_PORT = 9601, 9602


def say(text):
    print(text + "\n", end="", flush=True)     # ghi 1 lần: log của nhiều process không bị trộn giữa dòng


# ---------------- Mật mã: AES-CBC + HMAC-SHA256 (encrypt-then-MAC) ----------------
def subkeys(key):
    return hashlib.sha256(key + b"enc").digest(), hashlib.sha256(key + b"mac").digest()


def seal(key, obj):
    """Mã hóa obj (dict) -> chuỗi base64: IV | ciphertext | HMAC."""
    enc_key, mac_key = subkeys(key)
    iv = os.urandom(16)
    padder = padding.PKCS7(128).padder()
    data = padder.update(json.dumps(obj).encode()) + padder.finalize()
    enc = Cipher(algorithms.AES(enc_key), modes.CBC(iv)).encryptor()
    ct = iv + enc.update(data) + enc.finalize()
    tag = hmac.new(mac_key, ct, hashlib.sha256).digest()
    return base64.b64encode(ct + tag).decode()


def unseal(key, blob):
    """Kiểm tra HMAC trước, đúng thì mới giải mã. Sai -> ValueError."""
    enc_key, mac_key = subkeys(key)
    raw = base64.b64decode(blob)
    ct, tag = raw[:-32], raw[-32:]
    if not hmac.compare_digest(tag, hmac.new(mac_key, ct, hashlib.sha256).digest()):
        raise ValueError("HMAC mismatch")
    dec = Cipher(algorithms.AES(enc_key), modes.CBC(ct[:16])).decryptor()
    data = dec.update(ct[16:]) + dec.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    return json.loads(unpadder.update(data) + unpadder.finalize())


def b64(key):
    return base64.b64encode(key).decode()


def nonce():
    # số ngẫu nhiên đủ lớn để gần như không bao giờ trùng (trùng sẽ bị coi là replay)
    return secrets.randbelow(10 ** 9)


# ---------------- Mạng ----------------
def serve(port, handler_fn, ready):
    """Chạy mãi trong process gọi nó. `ready` báo cho process chính biết đã mở port."""
    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            for line in self.rfile:          # 1 kết nối có thể gửi nhiều message
                reply = handler_fn(json.loads(line))
                self.wfile.write((json.dumps(reply) + "\n").encode())
                self.wfile.flush()

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer((HOST, port), Handler)
    srv.daemon_threads = True
    ready.set()
    srv.serve_forever()


class Conn:
    def __init__(self, port):
        self.sock = socket.create_connection((HOST, port), timeout=3)
        self.f = self.sock.makefile("rw", encoding="utf-8")

    def call(self, msg):
        self.f.write(json.dumps(msg) + "\n")
        self.f.flush()
        return json.loads(self.f.readline())


# ---------------- KDC ----------------
class KDC:
    def __init__(self, keys):
        self.keys = keys            # khóa dài hạn dùng chung với từng người: {"Alice": K_A, "Server_Bob": K_B}

    def handle(self, msg):
        a, b, r_a = msg["from"], msg["to"], msg["nonce"]
        k_ab = os.urandom(32)
        ticket = seal(self.keys[b], {"client": a, "k_ab": b64(k_ab)})
        say("[KDC] Ticket_Bob Generated | Session Key K_AB Created.")
        return {"reply": seal(self.keys[a], {"nonce": r_a, "to": b, "k_ab": b64(k_ab), "ticket": ticket})}


# ---------------- Resource Server (Bob) ----------------
class Bob:
    def __init__(self, k_b):
        self.k_b = k_b
        self.sessions = {}          # client -> {"k_ab", "r_b", "ok", "seen"}
        self.data = {}

    def handle(self, msg):
        t = msg["type"]
        if t == "TICKET":                                    # bước (3) -> trả bước (4)
            tk = unseal(self.k_b, msg["ticket"])
            k_ab = base64.b64decode(tk["k_ab"])
            r_a2 = unseal(k_ab, msg["challenge"])["nonce"]
            r_b = nonce()
            self.sessions[tk["client"]] = {"k_ab": k_ab, "r_b": r_b, "ok": False, "seen": set()}
            say(f"[SERVER] Ticket_Bob Decrypted (client={tk['client']}) | Send R_A2-1, Challenge R_B = {r_b}")
            return {"reply": seal(k_ab, {"answer": r_a2 - 1, "nonce": r_b})}
        s = self.sessions.get(msg["client"])
        if s is None:
            return {"error": "no session"}
        if t == "CHALLENGE_REPLY":                           # bước (5)
            ok = unseal(s["k_ab"], msg["body"])["answer"] == s["r_b"] - 1
            s["ok"] = ok
            say(f"[SERVER] Nonce Challenge R_B = {s['r_b']} {'Verified' if ok else 'FAILED'}.")
            return {"ok": ok}
        if t == "RPC":
            if not s["ok"]:
                return {"error": "not authenticated"}
            try:
                req = unseal(s["k_ab"], msg["body"])
            except ValueError:
                say("[SERVER] HMAC Verification FAILED -> Packet bị sửa, từ chối!")
                return {"error": "integrity"}
            if req.get("dir") != "req":
                say("[SERVER] Gói không phải request (bị phản chiếu?) -> từ chối.")
                return {"error": "direction"}
            if req["nonce"] in s["seen"]:
                say(f"[SERVER] REPLAY DETECTED! Nonce {req['nonce']} đã dùng -> từ chối RPC.")
                return {"error": "replay"}
            s["seen"].add(req["nonce"])
            say(f"[SERVER] HMAC Verified OK | Nonce {req['nonce']} mới | Decrypted RPC Execution Successful.")
            result = self.execute(req["op"], req["args"])
            return {"body": seal(s["k_ab"], {"dir": "resp", "nonce": req["nonce"], "result": result})}
        return {"error": "unknown"}

    def execute(self, op, args):
        if op == "Write":
            self.data[args[0]] = args[1]
            say(f"[SERVER] Write({args[0]!r}, {args[1]}) -> data = {self.data}")
            return "OK"
        if op == "Read":
            return self.data.get(args[0])
        return "unknown op"


def run_kdc(keys, ready):
    serve(KDC_PORT, KDC(keys).handle, ready)


def run_bob(k_b, ready):            # Bob chỉ được đưa K_B, không biết K_A
    serve(BOB_PORT, Bob(k_b).handle, ready)


# ---------------- Client (Alice) ----------------
class Alice:
    def __init__(self, k_a):
        self.k_a = k_a
        self.k_ab = None
        self.bob = None
        self.last_packet = None     # "kẻ tấn công" bắt được gói này để replay
        self.last_response = None   # ... và cả response gần nhất của server
        self.nonce_of = {}          # body của gói đã gửi -> nonce của nó (để đối chiếu với response)

    def login(self):
        r_a1 = nonce()
        say(f"[CLIENT] Requesting Session Key for Server_Bob from KDC (Nonce R_A = {r_a1})...")
        resp = unseal(self.k_a, Conn(KDC_PORT).call({"from": "Alice", "to": "Server_Bob", "nonce": r_a1})["reply"])
        assert resp["nonce"] == r_a1 and resp["to"] == "Server_Bob", "KDC reply không khớp nonce!"
        self.k_ab = base64.b64decode(resp["k_ab"])
        say("[CLIENT] Decrypted Response (nonce khớp) | Ticket_Bob Forwarded to Server_Bob.")

        self.bob = Conn(BOB_PORT)
        r_a2 = nonce()
        r = unseal(self.k_ab, self.bob.call({"type": "TICKET", "ticket": resp["ticket"],
                                             "challenge": seal(self.k_ab, {"nonce": r_a2})})["reply"])
        assert r["answer"] == r_a2 - 1, "Bob không chứng minh được có K_AB!"
        say("[CLIENT] Bob trả R_A2-1 đúng -> Bob là thật. Gửi lại R_B-1.")
        ok = self.bob.call({"type": "CHALLENGE_REPLY", "client": "Alice",
                            "body": seal(self.k_ab, {"answer": r["nonce"] - 1})})["ok"]
        if ok:
            say("[CLIENT] Secure Channel Established with Server_Bob!")

    def make_packet(self, op, *args):
        n = nonce()
        packet = {"type": "RPC", "client": "Alice",
                  "body": seal(self.k_ab, {"dir": "req", "nonce": n, "op": op, "args": args})}
        say(f"[CLIENT] Executing Secure RPC: {op}{args} | Encrypted Payload + HMAC Sent (nonce {n}).")
        self.last_packet = packet       # kẻ nghe lén trên mạng cũng thấy được gói này
        self.nonce_of[packet["body"]] = n
        return packet

    def send(self, packet, forged_response=None):
        """forged_response: kẻ tấn công chặn response thật và đưa cho client 1 gói khác."""
        resp = self.bob.call(packet)
        if "body" in resp:
            self.last_response = resp
        if forged_response is not None:
            resp = forged_response
        if "body" not in resp:
            say(f"[CLIENT] RPC bị từ chối: {resp['error']}")
            return None
        try:
            reply = unseal(self.k_ab, resp["body"])
        except ValueError:
            say("[CLIENT] HMAC Verification FAILED -> Response bị sửa, bỏ qua!")
            return None
        want = self.nonce_of.get(packet["body"])
        if reply.get("dir") != "resp" or reply.get("nonce") != want:
            say(f"[CLIENT] RESPONSE REPLAY DETECTED! Response mang nonce {reply.get('nonce')}, "
                f"request vừa gửi là {want} -> bỏ qua.")
            return None
        say(f"[CLIENT] Response nonce khớp | RPC result = {reply['result']!r}")
        return reply["result"]

    def rpc(self, op, *args):
        return self.send(self.make_packet(op, *args))


def tamper(packet):
    """Kẻ tấn công lật 1 bit trong ciphertext."""
    raw = bytearray(base64.b64decode(packet["body"]))
    raw[20] ^= 0x01
    return dict(packet, body=base64.b64encode(bytes(raw)).decode())


def main():
    sys.stdout.reconfigure(line_buffering=True)     # giữ đúng thứ tự dòng với log của process con
    k_a, k_b = os.urandom(32), os.urandom(32)     # khóa dài hạn, đăng ký trước với KDC
    ready = mp.Event(), mp.Event()
    kdc = mp.Process(target=run_kdc, args=({"Alice": k_a, "Server_Bob": k_b}, ready[0]), daemon=True)
    bob = mp.Process(target=run_bob, args=(k_b, ready[1]), daemon=True)
    kdc.start()
    bob.start()
    if not all(event.wait(20) for event in ready):
        raise SystemExit("KDC hoặc Bob không khởi động được")
    say(f"[SYSTEM] 3 process: KDC pid={kdc.pid}, Server_Bob pid={bob.pid}, Client Alice pid={os.getpid()}")

    alice = Alice(k_a)
    print("===== 1. Xác thực qua KDC (Needham-Schroeder) =====")
    alice.login()

    print("\n===== 2. Secure RPC (AES-CBC + HMAC-SHA256) =====")
    alice.rpc("Write", "Balance", 500)
    normal = alice.rpc("Read", "Balance")

    print("\n===== 3. Tấn công REPLAY: gửi lại y nguyên gói đã nghe lén =====")
    alice.rpc("Write", "Balance", 600)
    say("[ATTACKER] Gửi lại y nguyên gói Write('Balance', 600) vừa bắt được...")
    replayed = alice.send(alice.last_packet)

    print("\n===== 4. Tấn công SỬA GÓI TIN trên đường truyền =====")
    packet = alice.make_packet("Write", "Balance", 999)
    say("[ATTACKER] Chặn gói tin, lật 1 bit trong ciphertext rồi mới chuyển tiếp...")
    tampered = alice.send(tamper(packet))
    after_tamper = alice.rpc("Read", "Balance")

    print("\n===== 5. Tấn công REPLAY RESPONSE: trả cho client một response cũ =====")
    old = alice.last_response                       # response hợp lệ của Read ở trên (Balance = 600)
    alice.rpc("Write", "Balance", 50)
    packet = alice.make_packet("Read", "Balance")
    say("[ATTACKER] Chặn response thật, phát lại response cũ (Balance = 600) cho client...")
    forged = alice.send(packet, forged_response=old)
    last = alice.rpc("Read", "Balance")

    print("\n===== Tổng kết =====")
    checks = [("RPC mã hóa chạy đúng", normal == 500),
              ("Request bị phát lại -> từ chối", replayed is None),
              ("Gói bị sửa -> từ chối, dữ liệu không đổi", tampered is None and after_tamper == 600),
              ("Response cũ bị phát lại -> client bỏ qua", forged is None and last == 50)]
    for name, good in checks:
        print(f"  {'PASS' if good else 'FAIL'}  {name}")
    if not all(good for _, good in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
