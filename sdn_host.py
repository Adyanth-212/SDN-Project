"""
SDN Host - simulates a network host that sends packets through the SDN controller.
Usage: python sdn_host.py <host_ip>
"""

import socket
import json
import sys


CONTROLLER_HOST = "127.0.0.1"
CONTROLLER_PORT = 6633


def send_cmd(cmd_dict):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((CONTROLLER_HOST, CONTROLLER_PORT))
        s.sendall(json.dumps(cmd_dict).encode())
        data = s.recv(65536)
        s.close()
        return json.loads(data.decode())
    except ConnectionRefusedError:
        print("ERROR: Controller not running. Start sdn_controller.py first.")
        sys.exit(1)


def check_access(src, dst):
    resp = send_cmd({"cmd": "check", "src": src, "dst": dst})
    allowed = resp.get("allowed", False)
    entry = resp.get("entry", {})
    status = "ALLOWED" if allowed else "BLOCKED"
    print("[%s] %s -> %s | Reason: %s" % (status, src, dst, entry.get("reason", "?")))
    return allowed


def interactive(my_ip):
    print("\n SDN Host: %s" % my_ip)
    print(" Commands: send <dst_ip> | quit")
    print()
    while True:
        try:
            line = input("host> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        parts = line.split()
        if parts[0] == "quit":
            break
        elif parts[0] == "send" and len(parts) == 2:
            check_access(my_ip, parts[1])
        else:
            print("Usage: send <dst_ip>")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sdn_host.py <your_ip>")
        print("Example: python sdn_host.py 10.0.0.1")
        sys.exit(1)
    my_ip = sys.argv[1]
    interactive(my_ip)
