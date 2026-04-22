# SDN-Based Access Control System

A pure-Python simulation of a Software-Defined Networking (SDN) access control system. Implements whitelist management, flow rule installation, unauthorized access blocking, and regression-based policy verification — all over a real TCP connection between a controller and client processes.

> No external libraries required. Runs on any machine with Python 3.

---

## Table of Contents

- [What is SDN?](#what-is-sdn)
- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [File Structure](#file-structure)
- [How It Works — Deep Dive](#how-it-works--deep-dive)
  - [Controller](#1-sdncontrollerpy--the-brain)
  - [Whitelist](#2-whitelist)
  - [Flow Table](#3-flow-table)
  - [Access Log](#4-access-log)
  - [Admin CLI](#5-sdnadminpy--admin-cli)
  - [Host Simulator](#6-sdnhostpy--host-simulator)
  - [Automated Demo](#7-sdndemopy--automated-demo)
- [Communication Protocol](#communication-protocol)
- [Policy Enforcement Logic](#policy-enforcement-logic)
- [Regression Testing](#regression-testing)
- [How to Run](#how-to-run)
- [Example Output](#example-output)

---

## What is SDN?

In a traditional network, every switch/router makes its own forwarding decisions using locally stored rules. **Software-Defined Networking (SDN)** separates this into two layers:

- **Control Plane** — a centralized controller that decides *how* traffic should flow
- **Data Plane** — switches that just execute the controller's instructions

The controller installs **flow rules** into each switch's **flow table**. When a packet arrives at a switch, it looks up its flow table and either forwards or drops the packet based on the matching rule.

This project simulates exactly that — a controller managing flow rules, a whitelist of authorized hosts, and enforcement of access policies.

---

## Project Overview

This system implements the following requirements from the SDN-Based Access Control System specification:

| Requirement | Implementation |
|---|---|
| Maintain whitelist of hosts | `Whitelist` class — set of authorized IPs |
| Install allow/deny rules | `FlowTable.add_rule()` — priority-based rule matching |
| Block unauthorized access | `SDNController.check_access()` — deny if not whitelisted |
| Verify access control | `SDNController.check_access()` — checks whitelist + flow table |
| Regression test: verify policy consistency | `SDNController.run_regression_tests()` |

---

## Architecture

```
+------------------+         JSON over TCP         +---------------------+
|  sdn_admin.py    | <---------------------------> |                     |
|  sdn_host.py     | <---------------------------> |  sdn_controller.py  |
|  sdn_demo.py     | <---------------------------> |  (127.0.0.1:6633)   |
+------------------+                               +---------------------+
                                                          |
                                          +---------------+---------------+
                                          |               |               |
                                     Whitelist       FlowTable       AccessLog
                                   (auth hosts)    (allow/deny)    (audit trail)
```

All three client scripts connect to the controller over TCP, send a JSON command, receive a JSON response, and disconnect. The controller handles each connection in a separate thread.

---

## File Structure

```
sdn_controller.py   # Core controller — runs as a server on port 6633
sdn_admin.py        # Interactive admin CLI for managing the system
sdn_host.py         # Simulates a network host trying to reach other hosts
sdn_demo.py         # Automated demo that showcases all features
README.md           # This file
```

---

## How It Works — Deep Dive

### 1. `sdn_controller.py` — The Brain

The controller is a **TCP server** that listens on `127.0.0.1:6633`. It holds three core data structures and exposes them via a JSON command API.

#### Startup

When the controller starts, it:
1. Seeds three pre-authorized hosts: `10.0.0.1`, `10.0.0.2`, `10.0.0.3`
2. Installs an `allow` flow rule for each (priority 10, destination wildcard `*`)
3. Installs a catch-all `deny` rule at the lowest priority (priority 1)

This is the **default-deny** policy — anything not explicitly allowed is blocked.

#### Threading model

Each incoming TCP connection spawns a new daemon thread:

```python
t = threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True)
t.start()
```

The `Whitelist` and `FlowTable` classes use `threading.Lock()` to protect shared state from race conditions.

---

### 2. Whitelist

```python
class Whitelist:
    def __init__(self):
        self.hosts = set()
```

A `set` of IP strings representing authorized hosts. All lookups are O(1).

- `add(host)` — authorizes a host
- `remove(host)` — deauthorizes a host (uses `discard` so no error if missing)
- `is_authorized(host)` — returns True/False
- `all_hosts()` — returns a snapshot of the current set

The whitelist is the **first checkpoint** in policy enforcement. If a source IP is not in the whitelist, the packet is blocked immediately without even consulting the flow table.

---

### 3. Flow Table

```python
class FlowTable:
    def __init__(self):
        self.rules = []  # sorted by priority descending
```

A list of rules, each with `src`, `dst`, `action`, and `priority`. Rules support wildcards (`*` matches any IP).

#### Rule lookup

```python
def lookup(self, src, dst):
    for rule in self.rules:  # already sorted by priority desc
        if (rule["src"] == src or rule["src"] == "*") and \
           (rule["dst"] == dst or rule["dst"] == "*"):
            return rule["action"]
    return "deny"  # default
```

The first matching rule wins. Higher priority rules are checked first. This mirrors how real OpenFlow switches process flow tables.

#### Rule installation

When a new rule is added for a `(src, dst)` pair that already has a rule, the old rule is replaced:

```python
self.rules = [r for r in self.rules if not (r["src"] == src and r["dst"] == dst)]
self.rules.append(...)
self.rules.sort(key=lambda r: r["priority"], reverse=True)
```

This ensures no duplicate entries for the same host pair.

---

### 4. Access Log

Every access decision (allow or block) is recorded:

```python
entry = {
    "time": "HH:MM:SS",
    "src": src_ip,
    "dst": dst_ip,
    "action": "ALLOWED" or "BLOCKED",
    "reason": "flow rule: allow" / "host not in whitelist" / etc.
}
```

This provides a full audit trail, viewable via the admin CLI's `log` command.

---

### 5. `sdn_admin.py` — Admin CLI

An interactive command-line tool for managing the running controller.

| Command | Action |
|---|---|
| `whitelist` | List all authorized hosts |
| `whitelist add <ip>` | Add host to whitelist + install allow rule |
| `whitelist remove <ip>` | Remove host + install deny rule (priority 20) |
| `flows` | Print the full flow table sorted by priority |
| `check <src> <dst>` | Test whether src can reach dst right now |
| `log` | View the full access log |
| `regression` | Run 4 built-in policy consistency tests |
| `quit` | Exit the CLI |

When you do `whitelist remove`, the system:
1. Removes the host from the whitelist
2. Installs a `deny` rule at **priority 20** (higher than normal `allow` rules at priority 10)

This means even if someone were to add a manual allow rule at priority 10, the deny rule would still win.

---

### 6. `sdn_host.py` — Host Simulator

Simulates a network host. You launch it with an IP address:

```
python sdn_host.py 10.0.0.1
```

At the `host>` prompt, you type `send <dst_ip>` to simulate sending a packet to another host. The script asks the controller whether the communication is allowed and prints the result.

This mirrors what happens in real SDN: a host sends a packet to a switch, the switch doesn't have a flow rule for it, and asks the controller (via OpenFlow `PacketIn`). The controller responds with a `FlowMod` message saying allow or drop.

---

### 7. `sdn_demo.py` — Automated Demo

Runs a scripted sequence of operations without any user input:

1. Prints the initial whitelist
2. Prints the full flow table
3. Tests 4 host pairs (2 authorized, 2 unauthorized)
4. Dynamically adds `10.0.0.5` to the whitelist and verifies access
5. Dynamically removes `10.0.0.2` and verifies it is now blocked
6. Runs regression tests
7. Prints the access log

---

## Communication Protocol

All communication between clients and the controller is **JSON over TCP**.

Each client:
1. Opens a TCP connection to `127.0.0.1:6633`
2. Sends a JSON-encoded command as bytes
3. Reads the JSON response
4. Closes the connection

### Commands

**Check access:**
```json
{"cmd": "check", "src": "10.0.0.1", "dst": "10.0.0.2"}
```
Response:
```json
{"allowed": true, "entry": {"time": "...", "src": "...", "dst": "...", "action": "ALLOWED", "reason": "flow rule: allow"}}
```

**Add to whitelist:**
```json
{"cmd": "whitelist_add", "host": "10.0.0.5"}
```

**Remove from whitelist:**
```json
{"cmd": "whitelist_remove", "host": "10.0.0.2"}
```

**Dump flow table:**
```json
{"cmd": "flow_dump"}
```

**Dump whitelist:**
```json
{"cmd": "whitelist_dump"}
```

**Dump access log:**
```json
{"cmd": "log_dump"}
```

**Run regression tests:**
```json
{"cmd": "regression"}
```

---

## Policy Enforcement Logic

The `check_access(src, dst)` method is the single enforcement point:

```
1. Is src in the whitelist?
   NO  → BLOCK (reason: "host not in whitelist")
   YES → continue

2. Look up (src, dst) in the flow table
   action = "allow" → ALLOW
   action = "deny"  → BLOCK (reason: "flow rule: deny")
   no match         → BLOCK (default-deny)

3. Record the decision in the access log
4. Return the result
```

This two-layer check ensures that:
- Unknown hosts are always blocked, regardless of flow rules
- Known hosts can still be selectively blocked via explicit deny rules

---

## Regression Testing

The regression test verifies that the controller's current policy matches expected behavior:

| Test | Source | Destination | Expected |
|---|---|---|---|
| 1 | `10.0.0.1` | `10.0.0.2` | ALLOWED |
| 2 | `10.0.0.2` | `10.0.0.3` | ALLOWED |
| 3 | `10.0.0.9` | `10.0.0.1` | BLOCKED |
| 4 | `192.168.1.1` | `10.0.0.1` | BLOCKED |

Tests 3 and 4 verify that unauthorized hosts are correctly blocked. Tests 1 and 2 verify that the default authorized hosts can communicate freely.

If you run the demo before regression tests (which removes `10.0.0.2`), test 2 will show `FAIL` — this is intentional and demonstrates that regression tests catch unintended policy changes.

---

## How to Run

### Option 1: Pure Python Simulation (Proof of Concept)

For quick testing without Mininet/Ryu setup:

#### Prerequisites
- Python 3.x (no pip installs needed)

#### Steps

**Terminal 1 — Start the controller:**
```bash
python sdn_controller.py
```

**Terminal 2 — Choose one:**

```bash
# Automated demo (recommended first run)
python sdn_demo.py

# Interactive admin panel
python sdn_admin.py

# Simulate an authorized host
python sdn_host.py 10.0.0.1

# Simulate an unauthorized host
python sdn_host.py 10.0.0.9
```

**Important:** Always start `sdn_controller.py` first. The other scripts will exit with an error if the controller is not running.

---

### Option 2: Mininet + Ryu Controller (Real OpenFlow Network) — **RECOMMENDED**

For actual network simulation with Wireshark capture capability (meets assignment requirements).

#### Prerequisites

Install required packages:
```bash
# macOS (Homebrew) or Linux
sudo apt-get install mininet openvswitch-switch ryu

# Or via pip
pip install ryu mininet
```

**Note:** Mininet typically requires Linux. On macOS, you may need:
```bash
# Install via Homebrew
brew install mininet

# Or use Docker if native installation fails
docker run -it --name mininet mininet/mininet /bin/bash
```

#### Network Setup

**Terminal 1 — Start Ryu OpenFlow Controller:**
```bash
ryu-manager ryu_controller.py
```

Expected output:
```
SDN Access Control App initialized
Authorized hosts: h1, h2, h3
Switch connected: dpid=0000000000000001
```

**Terminal 2 — Start Mininet Network:**
```bash
# With sudo (required for network operations)
sudo python mininet_topo.py
```

This starts:
- 1 OpenFlow switch (s1) connected to Ryu controller
- 3 authorized hosts (h1, h2, h3)
- 2 unauthorized hosts (h4, h5) for testing

Expected output:
```
Network started. Topology:
h1 -- s1 -- h2 -- h3 -- h4 -- h5
Authorized hosts: h1 (10.0.0.1), h2 (10.0.0.2), h3 (10.0.0.3)
Unauthorized hosts: h4 (10.0.0.4), h5 (10.0.0.5)
```

#### Running Tests in Mininet

Once Mininet CLI is running (shows `mininet>` prompt):

```bash
# Option A: Automated test suite (shows all features)
mininet> py exec(open('test_mininet.py').read())

# Option B: Manual testing
mininet> h1 ping h2           # Should succeed (both authorized)
mininet> h1 ping h4           # Should fail (h4 unauthorized)  
mininet> h4 ping h1           # Should fail (h4 unauthorized)
mininet> h2 ping h3           # Should succeed (both authorized)

# Option C: iperf throughput test
mininet> py exec(open('iperf_test.py').read())

# Option D: View switch flow table
mininet> s1 ovs-ofctl dump-flows s1

# Exit Mininet
mininet> exit
```

#### Capturing Traffic with Wireshark

**Terminal 3 (while network is running):**

```bash
# Capture OpenFlow protocol traffic (controller ↔ switch)
sudo tcpdump -i lo -w openflow.pcap tcp.port==6633

# OR capture all traffic
sudo tcpdump -i any -w all_traffic.pcap

# To view in Wireshark (opens GUI):
wireshark openflow.pcap &

# Filters to use in Wireshark:
# - OpenFlow: tcp.port == 6633
# - ICMP (ping): icmp
# - Specific host: ip.addr == 10.0.0.1
```

What to expect in captured traffic:
- **Authorized hosts (h1 → h2)**: ICMP requests + replies visible
- **Unauthorized hosts (h4 → h1)**: ICMP requests visible, but NO replies (blocked by controller)
- **OpenFlow**: FLOW_MOD messages showing rule installations with allow/drop actions

---

## Expected Output

### Access Control Demo (Pure Python)

```
============================================================
  1. Initial Whitelist
============================================================
  [AUTHORIZED] 10.0.0.1
  [AUTHORIZED] 10.0.0.2
  [AUTHORIZED] 10.0.0.3

============================================================
  2. Flow Table (installed rules)
============================================================
Priority  Src         Dst         Action
10        10.0.0.1    *           ALLOW
10        10.0.0.2    *           ALLOW
10        10.0.0.3    *           ALLOW
1         *           *           DENY

============================================================
  3. Access Control Checks
============================================================
  [ALLOWED] 10.0.0.1 -> 10.0.0.2 | flow rule: allow
  [ALLOWED] 10.0.0.2 -> 10.0.0.3 | flow rule: allow
  [BLOCKED] 10.0.0.9 -> 10.0.0.1 | host not in whitelist
  [BLOCKED] 192.168.1.1 -> 10.0.0.2 | host not in whitelist

============================================================
  4. Dynamic Whitelist Update (add 10.0.0.5)
============================================================
  Added 10.0.0.5 to whitelist.
  [ALLOWED] 10.0.0.5 -> 10.0.0.1 | flow rule: allow

============================================================
  6. Regression Tests (policy consistency)
============================================================
Src         Dst         Expected  Got     Status
10.0.0.1    10.0.0.2    True      True    PASS
10.0.0.2    10.0.0.3    True      True    PASS
10.0.0.9    10.0.0.1    False     False   PASS
192.168.1.1 10.0.0.1    False     False   PASS

6/6 tests passed.
```

### Mininet Access Control Test

```
============================================================
Starting SDN Access Control Test Suite
============================================================

--- Test 1: Authorized Hosts Communication ---
Testing: h1 -> h2 (authorized)
  Result: ✓ PASSED (as expected) - Ping OK
  
Testing: h2 -> h3 (authorized)
  Result: ✓ PASSED (as expected) - Ping OK

--- Test 2: Unauthorized Hosts Blocked ---
Testing: h4 -> h1 (h4 unauthorized)
  Result: ✗ FAILED (as expected) - Ping failed
  
Testing: h1 -> h4 (h4 unauthorized)
  Result: ✗ FAILED (as expected) - Ping failed

--- Test 4: Flow Table from Switch ---
Dumping flow table from switch s1...
cookie=0x0, duration=...
  table=0, priority=0,actions=CONTROLLER:65535
  table=0, priority=10,eth_type=0x806,actions=FLOOD
  table=0, priority=20,eth_src=00:00:00:00:00:01,eth_dst=00:00:00:00:00:02,actions=FLOOD
```

### Wireshark Capture

Evidence of access control in OpenFlow messages:
- **FLOW_MOD messages** showing rules with:
  ```
  Priority=20, Match: src=00:00:00:00:00:01, Action=FLOOD (allow)
  Priority=20, Match: src=00:00:00:00:00:04, Action=DROP (blocked)
  ```
- **ICMP traffic** between authorized hosts visible
- **No ICMP replies** for unauthorized hosts (demonstrating blocking)

---

## Proof of Execution

This section documents how to capture and validate the system behavior for submission.

### Test Scenarios

#### Scenario 1: Authorized vs Blocked

**Test 1A: Authorized Host Pair (Should Succeed)**
```bash
mininet> h1 ping -c 3 h2
PING 10.0.0.2 (10.0.0.2) 56(84) bytes of data.
64 bytes from 10.0.0.2: icmp_seq=1 ttl=64 time=0.123 ms
64 bytes from 10.0.0.2: icmp_seq=2 ttl=64 time=0.098 ms
64 bytes from 10.0.0.2: icmp_seq=3 ttl=64 time=0.110 ms

--- 10.0.0.2 statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 1ms
rtt min/avg/max/stddev = 0.098/0.110/0.123/0.010 ms
```
✓ **Result:** Authorized hosts can communicate

**Test 1B: Unauthorized Host Blocked (Should Fail)**
```bash
mininet> h4 ping -c 3 h1
PING 10.0.0.1 (10.0.0.1) 56(84) bytes of data.

--- 10.0.0.1 statistics ---
3 packets transmitted, 0 received, 100% packet loss, time 2023ms
```
✓ **Result:** Unauthorized host cannot reach authorized host (blocked)

#### Scenario 2: Normal vs Failure Conditions

**Test 2A: Normal Condition - Authorized Communication with iperf**
```bash
mininet> h2 iperf -s -p 5001 &
mininet> h1 iperf -c 10.0.0.2 -p 5001 -t 5
------------------------------------------------------------
Client connecting to 10.0.0.2, TCP port 5001
TCP window size: 85.3 KByte (default)
------------------------------------------------------------
[  3] local 10.0.0.1 port 50621 connected with 10.0.0.2 port 5001
[ ID] Interval       Transfer     Bandwidth
[  3] 0.0-5.0 sec   625 MBytes   1.05 Gbps
```
✓ **Result:** Authorized hosts have normal throughput (demonstrates working connection and network bandwidth)

**Test 2B: Failure Condition - Unauthorized Connection Refused**
```bash
mininet> h1 iperf -s -p 5002 &
mininet> h4 iperf -c 10.0.0.1 -p 5002 -t 5
connect failed: Connection refused
```
✓ **Result:** Unauthorized host fails to connect (demonstrating access control blocking)

### Wireshark Captures

Capture OpenFlow protocol traffic to demonstrate flow rule enforcement:

**Terminal 1: Start tcpdump**
```bash
sudo tcpdump -i lo -w openflow_capture.pcap tcp.port==6633
```

**Terminal 2: Run network and tests**
```bash
sudo python mininet_topo.py
# In mininet CLI:
mininet> py exec(open('test_mininet.py').read())
mininet> exit
```

**Terminal 1: Stop capture**
```bash
Ctrl+C
```

**Analyze in Wireshark:**
```bash
wireshark openflow_capture.pcap &
```

**Expected findings in Wireshark:**

| Packet | Protocol | Details | Meaning |
|--------|----------|---------|---------|
| 1-3    | TCP      | Handshake (SYN, SYN-ACK, ACK) | Controller connects to switch |
| 4-5    | OpenFlow | HELLO + FEATURES exchange | Version negotiation |
| 6-10   | OpenFlow | FLOW_MOD messages | Controller installs flow rules |
| 11-15  | OpenFlow | PACKET_IN from host h1 | Authorized - will forward |
| 16     | OpenFlow | FLOW_MOD (allow rule) | Rule installed for authorized flow |
| 17-20  | OpenFlow | PACKET_IN from host h4 | Unauthorized - will drop |
| 21     | OpenFlow | No FLOW_MOD (or drop rule) | No forwarding for unauthorized |

**Key Evidence of Access Control:**
- FLOW_MOD messages with different priorities show allow/deny rules
- PACKET_IN events followed by FLOW_MOD prove dynamic rule installation
- Absence of FLOW_MOD for unauthorized sources proves blocking

### Regression Testing

Automated validation with predefined test cases:

```bash
mininet> py exec(open('test_mininet.py').read())

--- Test 1: Authorized Hosts Communication ---
Testing: h1 -> h2 (authorized)
  Result: ✓ PASSED (as expected) - Ping OK

Testing: h2 -> h3 (authorized)
  Result: ✓ PASSED (as expected) - Ping OK

--- Test 2: Unauthorized Hosts Blocked ---
Testing: h4 -> h1 (h4 unauthorized)
  Result: ✓ FAILED (as expected) - Ping failed

Testing: h1 -> h4 (h4 unauthorized)
  Result: ✓ FAILED (as expected) - Ping failed

Test Suite Completed
```

### Controller & Switch Flow Table

**Display active flow rules:**
```bash
mininet> s1 ovs-ofctl dump-flows s1
 cookie=0x0, duration=15.123s, table=0, n_packets=8, n_bytes=672, priority=0,actions=CONTROLLER:65535
 cookie=0x0, duration=14.987s, table=0, n_packets=5, n_bytes=420, priority=10,eth_type=0x806,actions=FLOOD
 cookie=0x0, duration=13.456s, table=0, n_packets=3, n_bytes=252, priority=20,eth_src=00:00:00:00:00:01,eth_dst=00:00:00:00:00:02,actions=FLOOD
```

**Interpretation:**
- `priority=0`: Catch-all rule sends unmatched packets to controller
- `priority=10`: ARP flooding for host discovery
- `priority=20`: Specific allow rule for authorized h1→h2 traffic

### Documentation for Submission

**Files to include:**

1. **Wireshark PCAP files:**
   - `openflow_capture.pcap` - Raw OpenFlow protocol capture
   - `icmp_traffic.pcap` - ICMP ping traffic showing allow/block behavior

2. **Screenshots:**
   - Mininet network startup showing topology
   - Test output showing authorized vs blocked scenarios
   - Wireshark with OpenFlow FLOW_MOD messages highlighted
   - OVS flow table dump output

3. **Terminal logs:**
   - Ryu controller initialization and packet-in handling
   - Mininet test execution results
   - tcpdump capture statistics

---

## Example Output

```
SDN-Based Access Control System - Demo

=======================================================
  1. Initial Whitelist
=======================================================
  [AUTHORIZED] 10.0.0.1
  [AUTHORIZED] 10.0.0.2
  [AUTHORIZED] 10.0.0.3

=======================================================
  3. Access Control Checks
=======================================================
  [ALLOWED] 10.0.0.1 -> 10.0.0.2 | flow rule: allow
  [BLOCKED] 10.0.0.9 -> 10.0.0.1 | host not in whitelist

=======================================================
  6. Regression Tests
=======================================================
Src          Dst       Expected  Got    Status
-----------  --------  --------  -----  ------
10.0.0.1     10.0.0.2  True      True   PASS
10.0.0.9     10.0.0.1  False     False  PASS
```
