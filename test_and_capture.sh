#!/bin/bash
# Complete Testing Workflow - iperf + Wireshark

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║    SDN Testing: iperf + Wireshark Complete Workflow           ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Activate venv if needed
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
    echo ""
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1️⃣  iperf Performance Testing Guide"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
python3 iperf_demo.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2️⃣  Wireshark Traffic Analysis Guide"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
python3 wireshark_demo.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎯 Complete Workflow for Linux Submission"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

cat << 'EOF'
STEP 1: Setup Linux Environment
────────────────────────────────
- Ubuntu 20.04+ with Python 3.11
- Install: mininet, openvswitch, ryu, wireshark, tcpdump

STEP 2: Terminal 1 - Start Ryu Controller
─────────────────────────────────────────
$ ryu-manager ryu_controller.py

Expected output:
  SDN Access Control App initialized
  Authorized hosts: h1, h2, h3
  Switch connected: dpid=0000000000000001

STEP 3: Terminal 2 - Start Mininet Network
──────────────────────────────────────────
$ sudo python3 mininet_topo.py

Expected output:
  Network started. Topology:
  Authorized hosts: h1 (10.0.0.1), h2 (10.0.0.2), h3 (10.0.0.3)
  Unauthorized hosts: h4 (10.0.0.4), h5 (10.0.0.5)
  mininet>

STEP 4: Terminal 3 - Start Captures
───────────────────────────────────
# OpenFlow protocol capture (on lo interface)
$ sudo tcpdump -i lo -w openflow.pcap tcp.port==6633

# In another window - all traffic
$ sudo tcpdump -i any -w all_traffic.pcap

# View Wireshark (optional live monitoring)
$ wireshark &

STEP 5: Terminal 2 (Mininet) - Run Tests
────────────────────────────────────────
mininet> py exec(open('test_mininet.py').read())
[Wait for all tests to complete]

mininet> py exec(open('iperf_test.py').read())
[Watch iperf tests between hosts]

mininet> s1 ovs-ofctl dump-flows s1
[See installed flow rules]

mininet> exit

STEP 6: Terminal 3 - Stop Captures
──────────────────────────────────
Ctrl+C on tcpdump to stop capture

Expected output:
  X packets captured
  X packets received by filter
  X packets dropped by kernel

STEP 7: Analyze Captures
───────────────────────
$ wireshark openflow.pcap &

In Wireshark:
  1. Apply filter: tcp.port == 6633
  2. Look for FLOW_MOD messages
  3. Statistics → Protocol Hierarchy
  4. File → Export Packet Dissections → As CSV
  5. Screenshots for documentation

STEP 8: Verify Results
─────────────────────
Evidence to document:

✓ Mininet network created with:
  - 1 OpenFlow switch (s1)
  - 3 authorized hosts (h1, h2, h3)
  - 2 unauthorized hosts (h4, h5)

✓ Access control working:
  - Authorized hosts: ping succeeds (allowed)
  - Unauthorized hosts: ping fails (blocked)

✓ Performance testing (iperf):
  - Authorized pair: throughput ~1 Gbps
  - Unauthorized pair: connection refused

✓ Flow rules installed:
  - Priority 20: Authorized sources - ACTION=FLOOD (allow)
  - Priority 5+: ARP - ACTION=FLOOD (network operation)
  - Priority 0: Default - ACTION=CONTROLLER (send to app)

✓ OpenFlow protocol visible:
  - TCP handshake on port 6633
  - OpenFlow HELLO messages
  - FLOW_MOD messages for each rule
  - PACKET_IN from switch to controller

STEP 9: Create Submission Package
────────────────────────────────
Deliverables:
  ☐ openflow_capture.pcap      (PCAP file)
  ☐ all_traffic.pcap            (PCAP file)
  ☐ Screenshots:
    - Mininet startup
    - Test execution results
    - iperf throughput output
    - ovs-ofctl dump-flows output
    - Wireshark packet analysis
    - Flow statistics
  ☐ README.md with results
  ☐ All Python source code
  ☐ GitHub repo (public)

STEP 10: Documentation in README
───────────────────────────────
Add section: "Proof of Execution"
  - Expected output from test_mininet.py
  - Expected output from iperf_test.py
  - Analysis of captured traffic
  - Screenshots showing:
    * Authorized hosts communicating
    * Unauthorized hosts blocked
    * Flow rules installed
    * OpenFlow messages
    * Network statistics
EOF

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 Quick Reference"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

echo "Files in project:"
echo "  - mininet_topo.py         : Network topology (Mininet)"
echo "  - ryu_controller.py       : OpenFlow controller (Ryu)"
echo "  - test_mininet.py         : Automated regression tests"
echo "  - iperf_test.py           : Performance tests"
echo "  - iperf_demo.py           : iperf guide (this is what runs for macOS)"
echo "  - wireshark_demo.py       : Wireshark guide (this is what runs for macOS)"
echo "  - wireshark_guide.py      : Detailed Wireshark documentation"
echo "  - demo.py                 : Simulated demo (macOS)"
echo ""

echo "For macOS testing:"
echo "  $ bash run.sh             # Run demo"
echo ""

echo "For Linux testing:"
echo "  Terminal 1: ryu-manager ryu_controller.py"
echo "  Terminal 2: sudo python3 mininet_topo.py"
echo "  Terminal 3: sudo tcpdump -i lo -w openflow.pcap tcp.port==6633"
echo "  In Mininet: py exec(open('test_mininet.py').read())"
echo "  In Mininet: py exec(open('iperf_test.py').read())"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
