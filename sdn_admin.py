"""
SDN Admin CLI - manage the SDN controller.
Whitelist management, flow rule inspection, access log, regression tests.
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


def cmd_whitelist(args):
    if not args:
        resp = send_cmd({"cmd": "whitelist_dump"})
        hosts = resp.get("hosts", [])
        print("\nAuthorized Hosts (%d):" % len(hosts))
        for h in sorted(hosts):
            print("  " + h)
    elif args[0] == "add" and len(args) == 2:
        resp = send_cmd({"cmd": "whitelist_add", "host": args[1]})
        print(resp.get("msg", "done"))
    elif args[0] == "remove" and len(args) == 2:
        resp = send_cmd({"cmd": "whitelist_remove", "host": args[1]})
        print(resp.get("msg", "done"))
    else:
        print("Usage: whitelist [add <ip>|remove <ip>]")


def cmd_flows(args):
    resp = send_cmd({"cmd": "flow_dump"})
    rules = resp.get("rules", [])
    print("\nFlow Table (%d rules):" % len(rules))
    rows = [(r["priority"], r["src"], r["dst"], r["action"]) for r in rules]
    print_table(["Priority", "Src", "Dst", "Action"], rows)


def cmd_check(args):
    if len(args) < 2:
        print("Usage: check <src_ip> <dst_ip>")
        return
    resp = send_cmd({"cmd": "check", "src": args[0], "dst": args[1]})
    allowed = resp.get("allowed", False)
    entry = resp.get("entry", {})
    print("\nAccess Decision: %s" % ("ALLOWED" if allowed else "BLOCKED"))
    print("  Reason : %s" % entry.get("reason", "?"))
    print("  Src    : %s" % entry.get("src", "?"))
    print("  Dst    : %s" % entry.get("dst", "?"))
    print("  Time   : %s" % entry.get("time", "?"))


def cmd_log(args):
    resp = send_cmd({"cmd": "log_dump"})
    entries = resp.get("log", [])
    print("\nAccess Log (%d entries):" % len(entries))
    if not entries:
        print("  (empty)")
        return
    rows = [(e["time"], e["src"], e["dst"], e["action"], e["reason"]) for e in entries]
    print_table(["Time", "Src", "Dst", "Action", "Reason"], rows)


def cmd_regression(args):
    print("\nRunning regression tests...")
    resp = send_cmd({"cmd": "regression"})
    results = resp.get("results", [])
    rows = [(r["src"], r["dst"], r["expected"], r["got"], r["status"]) for r in results]
    print_table(["Src", "Dst", "Expected", "Got", "Status"], rows)
    passed = sum(1 for r in results if r["status"] == "PASS")
    print("\n%d/%d tests passed." % (passed, len(results)))


HELP = """
SDN Admin Commands:
  whitelist              - list authorized hosts
  whitelist add <ip>     - add host to whitelist (installs allow rule)
  whitelist remove <ip>  - remove host (installs deny rule)
  flows                  - show flow table
  check <src> <dst>      - test if src can reach dst
  log                    - show access log
  regression             - run policy consistency tests
  help                   - show this message
  quit                   - exit
"""


def main():
    print("\n SDN Access Control - Admin CLI")
    print(" Connected to controller at 127.0.0.1:6633")
    print(" Type 'help' for commands.\n")
    while True:
        try:
            line = input("admin> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        args = parts[1:]

        if cmd == "quit":
            break
        elif cmd == "help":
            print(HELP)
        elif cmd == "whitelist":
            cmd_whitelist(args)
        elif cmd == "flows":
            cmd_flows(args)
        elif cmd == "check":
            cmd_check(args)
        elif cmd == "log":
            cmd_log(args)
        elif cmd == "regression":
            cmd_regression(args)
        else:
            print("Unknown command. Type 'help'.")
    print("Bye.")


if __name__ == "__main__":
    main()
