"""Bầu cử Bully: 5 tiến trình OS riêng, nói chuyện qua TCP; giết coordinator P5."""
import json, multiprocessing as mp, socket, socketserver, threading, time

IDS = [1, 2, 3, 4, 5]
BASE = 9400
HEARTBEAT = 0.3
OK_WAIT = 0.6

def send(to, msg, timeout=0.3):
    try:
        with socket.create_connection(("127.0.0.1", BASE + to), timeout=timeout) as s:
            s.settimeout(timeout)
            s.sendall((json.dumps(msg) + "\n").encode())
            return s.makefile().readline().strip() or None
    except OSError:
        return None

class Peer:
    def __init__(self, pid, log_q):
        self.pid, self.q = pid, log_q
        self.leader = max(IDS)
        self.electing = False
        self.lock = threading.Lock()
        self.got_coordinator = threading.Event()

    def log(self, text):
        self.q.put(f"{time.time():.3f} [P{self.pid}] {text}")

    def handle(self, m):
        kind, src = m["type"], m["from"]
        if kind == "PING":
            return "PONG"
        if kind == "ELECTION":
            self.log(f"Recv ELECTION from P{src} -> Reply OK")
            threading.Thread(target=self.elect, daemon=True).start()
            return "OK"
        if kind == "COORDINATOR":
            self.leader = src
            self.got_coordinator.set()
            self.log(f"Recv COORDINATOR: leader mới là P{src}")
            return "ACK"

    def elect(self):
        with self.lock:
            if self.electing:
                return
            self.electing = True
        try:
            while True:
                self.got_coordinator.clear()
                higher = [i for i in IDS if i > self.pid]
                if higher:
                    self.log("Send ELECTION -> " + ", ".join(f"P{i}" for i in higher))
                oks = [i for i in higher if send(i, {"type": "ELECTION", "from": self.pid}) == "OK"]
                if not oks:
                    self.leader = self.pid
                    if higher:
                        self.log("Timeout, không ai cao hơn trả lời -> NEW LEADER!")
                    others = [i for i in IDS if i != self.pid]
                    alive = [i for i in others if send(i, {"type": "COORDINATOR", "from": self.pid}) == "ACK"]
                    self.log("Broadcast COORDINATOR victory -> " + ", ".join(f"P{i}" for i in alive))
                    return
                if self.got_coordinator.wait(OK_WAIT * len(IDS)):
                    return
                self.log("Không nhận được COORDINATOR -> bầu lại")
        finally:
            self.electing = False

    def monitor(self):
        # P2 có timeout ngắn nhất nên thường phát hiện trước (giống log mẫu)
        period = HEARTBEAT if self.pid == 2 else HEARTBEAT * 4
        while True:
            time.sleep(period)
            if self.leader != self.pid and not self.electing:
                target = self.leader      # PING có thể mất thời gian, leader có thể đổi trong lúc chờ
                if send(target, {"type": "PING", "from": self.pid}) != "PONG" and self.leader == target:
                    self.log(f"Timeout detected (P{target})! Initiating Election...")
                    self.elect()

def run_peer(pid, q, recovered=False):
    peer = Peer(pid, q)
    class H(socketserver.StreamRequestHandler):
        def handle(self):
            res = peer.handle(json.loads(self.rfile.readline()))
            self.wfile.write((res + "\n").encode())
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", BASE + pid), H)
    srv.daemon_threads = True
    threading.Thread(target=peer.monitor, daemon=True).start()
    q.put(f"{time.time():.3f} [P{pid}] sẵn sàng, leader = P{peer.leader}")
    if recovered:        # tiến trình vừa hồi phục luôn mở một cuộc bầu cử
        threading.Thread(target=peer.elect, daemon=True).start()
    srv.serve_forever()

def drain(q, seconds):
    end, out = time.time() + seconds, []
    while time.time() < end:
        try:
            line = q.get(timeout=0.05)
            out.append(line); print(line.split(" ", 1)[1], flush=True)
        except Exception:
            pass
    return out

def spawn(pid, q, recovered=False):
    p = mp.Process(target=run_peer, args=(pid, q, recovered), daemon=True)
    p.start()
    return p

def leaders():
    return [p for p in IDS if send(p, {"type": "PING", "from": 0}) == "PONG"]

def main():
    q = mp.Queue()
    procs = {}
    for i in reversed(IDS):
        procs[i] = spawn(i, q); time.sleep(0.15)
    drain(q, 1.5)

    print("\n[SYSTEM] Active Leader P5 terminated.")
    t0 = time.time(); procs[5].kill(); procs[5].join()
    out = drain(q, 4)
    wins = [l for l in out if "Broadcast COORDINATOR" in l]
    assert wins and "[P4]" in wins[-1], "P4 phải thắng"
    print(f"[SYSTEM] P4 làm leader sau {float(wins[0].split()[0]) - t0:.2f} giây")

    print("\n[SYSTEM] P5 khởi động lại -> giành lại quyền (tính chất 'bully').")
    procs[5] = spawn(5, q, recovered=True)
    out = drain(q, 2.5)
    assert any("[P5]" in l and "Broadcast COORDINATOR" in l for l in out)
    for p in procs.values():
        p.kill()

if __name__ == "__main__":
    main()
