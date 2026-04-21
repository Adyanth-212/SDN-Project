"""
SDN Demo - runs automated tests showing all system features.
Start sdn_controller.py first, then run this.
"""

import socket
import json
import time


CONTROLLER_HOST = "127.0.0.1"
CONTROLLER_PORT = 6633


def send_cmd(cmd_dict):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((CONTROLLER_HOST, CONTROLLER_PORT))
    s.sendall(json.dumps(cmd_dict).encode())
    data = s.recv(65536)
    s.close()
    return json.loads(data.decode())


def divider(title):
    print("\n" + "=" * 55)
    print("  " + title)
    print("=" * 55)


def print_table(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    fmt = "  ".join("{:<" + str(w) + "}" for w in widths)
    print(fmt.format(*headers))
    print("  ".join("-" * w for w in widths))
    for row in rows:
        print(fmt.format(*[str(c) for c in row]))


def main():
    print("\n SDN-Based Access Control System - Demo")
    print(" (Make sure sdn_controller.py is running)\n")
    time.sleep(0.5)

    # 1. Show initial whitelist
    divider("1. Initial Whitelist")
    resp = send_cmd({"cmd": "whitelist_dump"})
    for h in sorted(resp["hosts"]):
        print("  [AUTHORIZED] " + h)

    # 2. Show initial flow table
    divider("2. Flow Table (installed rules)")
    resp = send_cmd({"cmd": "flow_dump"})
    rows = [(r["priority"], r["src"], r["dst"], r["action"]) for r in resp["rules"]]
    print_table(["Priority", "Src", "Dst", "Action"], rows)

    # 3. Access control checks
    divider("3. Access Control Checks")
    tests = [
        ("10.0.0.1", "10.0.0.2"),   # authorized
        ("10.0.0.3", "10.0.0.1"),   # authorized
        ("10.0.0.9", "10.0.0.1"),   # not authorized
        ("172.16.0.5", "10.0.0.2"), # not authorized
    ]
    for src, dst in tests:
        resp = send_cmd({"cmd": "check", "src": src, "dst": dst})
        allowed = resp["allowed"]
        reason = resp["entry"]["reason"]
        tag = "ALLOWED" if allowed else "BLOCKED"
        print("  [%s] %s -> %s | %s" % (tag, src, dst, reason))
        time.sleep(0.1)

    # 4. Add new host dynamically
    divider("4. Dynamic Whitelist Update (add 10.0.0.5)")
    send_cmd({"cmd": "whitelist_add", "host": "10.0.0.5"})
    print("  Added 10.0.0.5 to whitelist.")
    resp = send_cmd({"cmd": "check", "src": "10.0.0.5", "dst": "10.0.0.1"})
    tag = "ALLOWED" if resp["allowed"] else "BLOCKED"
    print("  [%s] 10.0.0.5 -> 10.0.0.1 | %s" % (tag, resp["entry"]["reason"]))

    # 5. Remove a host dynamically
    divider("5. Dynamic Whitelist Update (remove 10.0.0.2)")
    send_cmd({"cmd": "whitelist_remove", "host": "10.0.0.2"})
    print("  Removed 10.0.0.2 (deny rule installed).")
    resp = send_cmd({"cmd": "check", "src": "10.0.0.2", "dst": "10.0.0.1"})
    tag = "ALLOWED" if resp["allowed"] else "BLOCKED"
    print("  [%s] 10.0.0.2 -> 10.0.0.1 | %s" % (tag, resp["entry"]["reason"]))

    # 6. Regression tests
    divider("6. Regression Tests (policy consistency)")
    resp = send_cmd({"cmd": "regression"})
    rows = [(r["src"], r["dst"], str(r["expected"]), str(r["got"]), r["status"])
            for r in resp["results"]]
    print_table(["Src", "Dst", "Expected", "Got", "Status"], rows)

    # 7. Access log
    divider("7. Access Log")
    resp = send_cmd({"cmd": "log_dump"})
    entries = resp["log"]
    rows = [(e["time"], e["src"], e["dst"], e["action"]) for e in entries[-10:]]
    print_table(["Time", "Src", "Dst", "Action"], rows)
    if len(entries) > 10:
        print("  ... (%d total entries, showing last 10)" % len(entries))

    print("\n Demo complete.\n")


if __name__ == "__main__":
    main()
