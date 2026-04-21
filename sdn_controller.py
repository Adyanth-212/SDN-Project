"""
SDN-Based Access Control System - Controller
Simulates an SDN controller with flow table management and policy enforcement.
"""

import socket
import threading
import json
import time
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S"
)
log = logging.getLogger("SDN-Controller")


class FlowTable:
    """Simulates an SDN switch flow table."""

    def __init__(self):
        self.rules = []  # list of dicts: {src, dst, action, priority}
        self.lock = threading.Lock()

    def add_rule(self, src, dst, action, priority=10):
        with self.lock:
            # Remove existing rule for same src/dst pair
            self.rules = [r for r in self.rules if not (r["src"] == src and r["dst"] == dst)]
            self.rules.append({"src": src, "dst": dst, "action": action, "priority": priority})
            self.rules.sort(key=lambda r: r["priority"], reverse=True)
        log.info("Flow rule installed: %s -> %s = %s (priority %d)", src, dst, action, priority)

    def remove_rule(self, src, dst):
        with self.lock:
            before = len(self.rules)
            self.rules = [r for r in self.rules if not (r["src"] == src and r["dst"] == dst)]
            removed = before - len(self.rules)
        if removed:
            log.info("Flow rule removed: %s -> %s", src, dst)
        return removed > 0

    def lookup(self, src, dst):
        with self.lock:
            for rule in self.rules:
                src_match = rule["src"] == src or rule["src"] == "*"
                dst_match = rule["dst"] == dst or rule["dst"] == "*"
                if src_match and dst_match:
                    return rule["action"]
        return "deny"  # default-deny

    def dump(self):
        with self.lock:
            return list(self.rules)


class Whitelist:
    """Maintains the authorized host whitelist."""

    def __init__(self):
        self.hosts = set()
        self.lock = threading.Lock()

    def add(self, host):
        with self.lock:
            self.hosts.add(host)
        log.info("Host whitelisted: %s", host)

    def remove(self, host):
        with self.lock:
            self.hosts.discard(host)
        log.info("Host removed from whitelist: %s", host)

    def is_authorized(self, host):
        with self.lock:
            return host in self.hosts

    def all_hosts(self):
        with self.lock:
            return set(self.hosts)


class AccessLog:
    """Records all access decisions."""

    def __init__(self):
        self.entries = []
        self.lock = threading.Lock()

    def record(self, src, dst, action, reason=""):
        entry = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "src": src,
            "dst": dst,
            "action": action,
            "reason": reason
        }
        with self.lock:
            self.entries.append(entry)
        return entry

    def get_all(self):
        with self.lock:
            return list(self.entries)


class SDNController:
    """
    SDN controller that:
    - Maintains whitelist of authorized hosts
    - Installs allow/deny rules into the flow table
    - Blocks unauthorized access
    - Verifies access control via regression tests
    """

    def __init__(self, host="127.0.0.1", port=6633):
        self.host = host
        self.port = port
        self.whitelist = Whitelist()
        self.flow_table = FlowTable()
        self.access_log = AccessLog()
        self.server_sock = None
        self.running = False
        self.clients = {}  # addr -> socket

        # Seed some default authorized hosts
        for h in ["10.0.0.1", "10.0.0.2", "10.0.0.3"]:
            self.whitelist.add(h)
            self.flow_table.add_rule(h, "*", "allow", priority=10)

        # Install a catch-all deny rule at lowest priority
        self.flow_table.add_rule("*", "*", "deny", priority=1)

    def install_allow(self, src, dst="*"):
        self.whitelist.add(src)
        self.flow_table.add_rule(src, dst, "allow", priority=10)

    def install_deny(self, src, dst="*"):
        self.whitelist.remove(src)
        self.flow_table.add_rule(src, dst, "deny", priority=20)

    def check_access(self, src, dst):
        """Main policy enforcement point."""
        if not self.whitelist.is_authorized(src):
            entry = self.access_log.record(src, dst, "BLOCKED", "host not in whitelist")
            log.warning("BLOCKED %s -> %s (not whitelisted)", src, dst)
            return False, entry

        action = self.flow_table.lookup(src, dst)
        if action == "allow":
            entry = self.access_log.record(src, dst, "ALLOWED", "flow rule: allow")
            log.info("ALLOWED %s -> %s", src, dst)
            return True, entry
        else:
            entry = self.access_log.record(src, dst, "BLOCKED", "flow rule: deny")
            log.warning("BLOCKED %s -> %s (deny rule)", src, dst)
            return False, entry

    def run_regression_tests(self):
        """Verify policy consistency across known host pairs."""
        log.info("=== Running Regression Tests ===")
        tests = [
            ("10.0.0.1", "10.0.0.2", True),   # whitelisted -> should pass
            ("10.0.0.2", "10.0.0.3", True),   # whitelisted -> should pass
            ("10.0.0.9", "10.0.0.1", False),  # not whitelisted -> should block
            ("192.168.1.1", "10.0.0.1", False), # unknown -> should block
        ]
        passed = 0
        failed = 0
        results = []
        for src, dst, expected in tests:
            allowed, _ = self.check_access(src, dst)
            ok = allowed == expected
            status = "PASS" if ok else "FAIL"
            results.append((src, dst, expected, allowed, status))
            if ok:
                passed += 1
            else:
                failed += 1
            log.info("[%s] %s -> %s | expected=%s got=%s", status, src, dst, expected, allowed)
        log.info("=== Regression: %d passed, %d failed ===", passed, failed)
        return results

    def handle_client(self, conn, addr):
        client_ip = addr[0]
        log.info("Switch/host connected: %s", client_ip)
        self.clients[addr] = conn
        try:
            while self.running:
                data = conn.recv(4096)
                if not data:
                    break
                try:
                    msg = json.loads(data.decode())
                    response = self.process_message(msg)
                    conn.sendall(json.dumps(response).encode())
                except json.JSONDecodeError:
                    conn.sendall(json.dumps({"error": "invalid JSON"}).encode())
        except (ConnectionResetError, BrokenPipeError, OSError):
            pass
        finally:
            del self.clients[addr]
            conn.close()
            log.info("Disconnected: %s", client_ip)

    def process_message(self, msg):
        """Process incoming control messages from hosts/switches."""
        cmd = msg.get("cmd", "")

        if cmd == "check":
            src = msg.get("src", "")
            dst = msg.get("dst", "")
            allowed, entry = self.check_access(src, dst)
            return {"allowed": allowed, "entry": entry}

        elif cmd == "whitelist_add":
            host = msg.get("host", "")
            self.install_allow(host)
            return {"status": "ok", "msg": host + " added to whitelist"}

        elif cmd == "whitelist_remove":
            host = msg.get("host", "")
            self.install_deny(host)
            return {"status": "ok", "msg": host + " removed, deny rule installed"}

        elif cmd == "flow_dump":
            return {"rules": self.flow_table.dump()}

        elif cmd == "whitelist_dump":
            return {"hosts": list(self.whitelist.all_hosts())}

        elif cmd == "log_dump":
            return {"log": self.access_log.get_all()}

        elif cmd == "regression":
            results = self.run_regression_tests()
            return {"results": [
                {"src": r[0], "dst": r[1], "expected": r[2], "got": r[3], "status": r[4]}
                for r in results
            ]}

        else:
            return {"error": "unknown command: " + cmd}

    def start(self):
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind((self.host, self.port))
        self.server_sock.listen(10)
        self.running = True
        log.info("SDN Controller listening on %s:%d", self.host, self.port)

        try:
            while self.running:
                try:
                    conn, addr = self.server_sock.accept()
                    t = threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True)
                    t.start()
                except OSError:
                    break
        finally:
            self.server_sock.close()

    def stop(self):
        self.running = False
        if self.server_sock:
            self.server_sock.close()


if __name__ == "__main__":
    ctrl = SDNController()
    print("\n SDN Access Control Controller")
    print(" Authorized hosts: 10.0.0.1, 10.0.0.2, 10.0.0.3")
    print(" Listening on 127.0.0.1:6633")
    print(" Press Ctrl+C to stop\n")
    try:
        ctrl.start()
    except KeyboardInterrupt:
        print("\nShutting down controller.")
        ctrl.stop()
