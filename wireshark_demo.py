"""Wireshark Network Traffic Analysis - macOS Demo.

This demonstrates how Wireshark captures and analyzes network traffic.
For actual testing, run on Linux with Mininet + tcpdump.

Wireshark captures packets and shows:
1. OpenFlow messages (controller ↔ switch)
2. ICMP packets (ping between hosts)
3. TCP traffic (iperf throughput)
4. Evidence of access control (allowed vs blocked)

Usage:
    python3 wireshark_demo.py
"""

import subprocess
import sys

print("\n" + "="*70)
print("Wireshark Network Analysis - macOS Demo")
print("="*70)

print("\n1. What is Wireshark?")
print("   " + "-"*60)
print("""
Wireshark is a network protocol analyzer that:
  - Captures live network traffic in real-time
  - Shows packet-by-packet details (source, dest, protocol, etc)
  - Filters traffic by protocol, IP, port, etc
  - Displays flow diagrams and statistics
  - Essential for debugging network issues and proving functionality
""")

print("\n2. Wireshark Installation (macOS)")
print("   " + "-"*60)

# Check if Wireshark is installed
try:
    result = subprocess.run(["which", "wireshark"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✅ Wireshark found at: {result.stdout.strip()}")
    else:
        print("❌ Wireshark not installed\n")
        print("Install via Homebrew:")
        print("  brew install wireshark")
        print("  sudo chmod +r /dev/bpf/*")
except Exception as e:
    print(f"❌ Cannot check Wireshark: {e}")

print("\n3. tcpdump Installation (for capturing)")
print("   " + "-"*60)

try:
    result = subprocess.run(["which", "tcpdump"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✅ tcpdump found at: {result.stdout.strip()}")
    else:
        print("❌ tcpdump not installed (usually pre-installed on macOS)")
except Exception as e:
    print(f"Cannot check tcpdump: {e}")

print("\n4. How Wireshark Works")
print("   " + "-"*60)
print("""
Step 1: Start capture
  - Wireshark captures all packets on network interface
  - Saves to PCAP file (packet capture format)

Step 2: Generate traffic
  - Run tests (pings, iperf, etc)
  - Packets are captured in real-time

Step 3: Analyze captured file
  - Open PCAP in Wireshark
  - Filter by protocol, IP, port
  - Inspect individual packets
  - Generate statistics
""")

print("\n5. Capturing with tcpdump (macOS/Linux)")
print("   " + "-"*60)
print("""
Basic capture (all interfaces):
  sudo tcpdump -i any -w traffic.pcap

Capture OpenFlow traffic only (port 6633):
  sudo tcpdump -i lo -w openflow.pcap tcp.port==6633

Capture ICMP (ping):
  sudo tcpdump -i any icmp -w ping.pcap

View capture in real-time:
  sudo tcpdump -i any
  (shows packets as they arrive - Ctrl+C to stop)

Stop capture:
  Ctrl+C
""")

print("\n6. Key Filters in Wireshark")
print("   " + "-"*60)
print("""
Display filters (after capture):
  tcp.port == 6633        → Show OpenFlow traffic
  icmp                    → Show ICMP (ping) packets
  ip.addr == 10.0.0.1     → Show traffic to/from host
  tcp.flags.syn == 1      → Show TCP SYN packets
  eth.src == 00:00:00:00:00:01  → Show packets from MAC address
  
Combine filters:
  (icmp or arp) and ip.src==10.0.0.1
  tcp.port==5001 and ip.addr==10.0.0.1
""")

print("\n7. What to Look For in OpenFlow Captures")
print("   " + "-"*60)
print("""
Authorized host communication (h1 → h2):
  ✓ ICMP Echo Request from h1
  ✓ ICMP Echo Reply from h2
  ✓ FLOW_MOD message installing allow rule
  ✓ Packets forwarded successfully

Unauthorized host attempt (h4 → h1):
  ✓ ICMP Echo Request from h4
  ✗ NO ICMP Echo Reply (blocked)
  ✓ FLOW_MOD message installing DROP rule
  ✗ Packets dropped by switch
  
OpenFlow protocol messages:
  - HELLO: Version negotiation
  - FEATURES_REQUEST/REPLY: Switch capabilities
  - FLOW_MOD: Install/modify rules
  - PACKET_IN: Packet sent to controller
  - PACKET_OUT: Packet sent from controller
""")

print("\n8. Complete Testing Workflow with Captures")
print("   " + "-"*60)
print("""
Terminal 1: Start Ryu controller
  $ ryu-manager ryu_controller.py

Terminal 2: Start tcpdump capture
  $ sudo tcpdump -i lo -w openflow.pcap tcp.port==6633
  Listening on lo...

Terminal 3: Start Mininet
  $ sudo python3 mininet_topo.py
  
  In Mininet CLI:
    mininet> py exec(open('test_mininet.py').read())
    mininet> py exec(open('iperf_test.py').read())
    mininet> exit

Back to Terminal 2:
  [Ctrl+C] to stop capture

Terminal 4: Analyze capture
  $ wireshark openflow.pcap &
  (Wireshark GUI opens)
  
  Apply filters and inspect packets
""")

print("\n9. Statistics and Visualization in Wireshark")
print("   " + "-"*60)
print("""
Menu options:
  Statistics → Endpoints
    Shows all hosts that communicated
    
  Statistics → Conversations
    Shows communication pairs (src IP ↔ dst IP)
    
  Statistics → Protocol Hierarchy
    Breaks down packet types by protocol
    
  Tools → Flow Graph
    Visualizes packet sequence over time
    
  File → Export Packet Dissections → As CSV
    Export data for reports/submissions
""")

print("\n10. macOS vs Linux Differences")
print("   " + "-"*60)
print("""
macOS Mininet status:
  ✗ Cannot run full Mininet (requires Linux)
  ✗ Cannot run real Ryu controller (requires Python 3.11)
  ✓ Can capture local traffic with Wireshark
  ✓ Can analyze PCAP files from Linux systems

Recommended: Set up Linux VM or use cloud Linux instance
  Ubuntu: apt-get install mininet openvswitch-switch ryu wireshark
  CentOS: yum install mininet openvswitch ryu wireshark
""")

print("\n11. Analysis Checklist for Submission")
print("   " + "-"*60)
print("""
Capture files to collect:
  ☐ openflow_capture.pcap    (OpenFlow protocol messages)
  ☐ icmp_traffic.pcap         (Ping traffic)
  ☐ iperf_traffic.pcap        (Throughput test traffic)

Screenshots to document:
  ☐ Mininet topology startup
  ☐ Test output (ping success/failure)
  ☐ iperf throughput results
  ☐ Flow table dump (ovs-ofctl dump-flows s1)
  ☐ Wireshark OpenFlow FLOW_MOD messages
  ☐ Wireshark statistics (endpoints, conversations)

Analysis points:
  ☐ Confirmed: Authorized hosts can communicate
  ☐ Confirmed: Unauthorized hosts blocked
  ☐ Confirmed: Flow rules installed correctly
  ☐ Confirmed: OpenFlow protocol working
  ☐ Confirmed: Access control enforced at switch level
""")

print("\n12. Common Issues and Solutions")
print("   " + "-"*60)
print("""
"Permission denied" on tcpdump:
  Solution: Use sudo
    sudo tcpdump -i lo -w capture.pcap

Cannot see any traffic in Wireshark:
  Solution: Check you're capturing on right interface
    tcpdump -i any  (all interfaces)
    tcpdump -i lo   (localhost only)

Capture file is empty:
  Solution: Make sure traffic is happening during capture
    Start tcpdump BEFORE running tests

Cannot open PCAP file:
  Solution: Wireshark should auto-detect PCAP format
    File → Open → select .pcap file
""")

print("\n13. Converting Between Capture Formats")
print("   " + "-"*60)
print("""
tcpdump PCAP → Wireshark:
  (PCAP is native Wireshark format - just open directly)

Wireshark → CSV (for reports):
  File → Export Packet Dissections → As CSV
  This creates spreadsheet of all packets

Merge multiple captures:
  mergecap -w combined.pcap capture1.pcap capture2.pcap
  (mergecap usually comes with Wireshark)
""")

print("\n" + "="*70)
print("Summary")
print("="*70)
print("""
✓ macOS: Can use Wireshark GUI
✓ macOS: Can capture local traffic with tcpdump/Wireshark
✓ macOS: Can open and analyze PCAP files from Linux

✗ macOS: Cannot run Mininet (generate traffic to capture)
✗ macOS: Cannot run Ryu controller

⭐ SOLUTION: Generate captures ON LINUX, then analyze:
  1. Run Mininet + Ryu on Linux VM
  2. Capture PCAP files with tcpdump
  3. Transfer PCAP files to macOS
  4. Analyze in Wireshark on macOS
  5. Generate screenshots and reports
""")

print("""
Next: Create Linux test environment for complete workflow
       (VirtualBox VM with Ubuntu + Mininet + Ryu)
""")

print("")
