"""iperf Performance Testing - macOS Demo Version.

This demonstrates how iperf works and what to expect.
For actual testing, use on Linux with Mininet.

iperf measures network throughput between hosts:
- Server: listens on port 5001
- Client: connects to server and sends data
- Result: Throughput in Mbps

Usage:
    python3 iperf_demo.py
"""

import subprocess
import time
import sys

print("\n" + "="*70)
print("iperf Network Performance Testing - Demo")
print("="*70)

print("\n1. What is iperf?")
print("   " + "-"*60)
print("""
iperf measures network throughput and performance:
  - Tests bandwidth between two hosts
  - Shows data transfer rate (Mbps)
  - Identifies network bottlenecks
  - Essential for SDN demonstrations
""")

print("\n2. iperf Workflow")
print("   " + "-"*60)
print("""
Step 1: Start iperf server on destination host
  $ iperf -s -p 5001
  Listening on TCP port 5001

Step 2: Run iperf client from source host
  $ iperf -c <server_ip> -p 5001 -t 10
  Connecting to server at <server_ip>
  Testing for 10 seconds...

Step 3: See throughput results
  [ ID] Interval       Transfer     Bandwidth
  [  5] 0.0-10.0 sec   625 MBytes   1.05 Gbps
""")

print("\n3. iperf Command Flags")
print("   " + "-"*60)
print("""
Server side:
  -s              : Run in server mode (listen)
  -p PORT         : Use specific port (default 5001)
  
Client side:
  -c SERVER_IP    : Connect to server
  -p PORT         : Server port
  -t SECONDS      : Test duration (default 10)
  -b BITRATE      : Target bandwidth (e.g., -b 10M)
  -P STREAMS      : Parallel streams (e.g., -P 4)
  -u              : UDP mode (default TCP)
""")

print("\n4. Expected Output")
print("   " + "-"*60)
print("""
Server terminal shows:
  iperf 2.0.12 -- Copyright (c) 2001, 2002, 2003 NLANR/DREN
  Server listening on TCP port 5001
  TCP window size: 85.3 KByte (default)
  [  4] local 10.0.0.2 port 5001 connected with 10.0.0.1
  [ ID] Interval       Transfer     Bandwidth
  [  4] 0.0-10.0 sec   625 MBytes   1.05 Gbps

Client terminal shows (same output):
  [  3] local 10.0.0.1 port 50621 connected with 10.0.0.2 port 5001
  [ ID] Interval       Transfer     Bandwidth  
  [  3] 0.0-10.0 sec   625 MBytes   1.05 Gbps
""")

print("\n5. Testing Access Control with iperf")
print("   " + "-"*60)
print("""
For authorized hosts (should succeed):
  mininet> h2 iperf -s -p 5001 &
  mininet> h1 iperf -c 10.0.0.2 -p 5001 -t 5
  
  ✓ Result: CONNECTED - Throughput ~1 Gbps

For unauthorized hosts (should fail):
  mininet> h1 iperf -s -p 5002 &
  mininet> h4 iperf -c 10.0.0.1 -p 5002 -t 5
  
  ✗ Result: CONNECTION REFUSED - Cannot reach h1
""")

print("\n6. Mininet iperf Test Suite")
print("   " + "-"*60)
print("""
In Mininet CLI:
  mininet> py exec(open('iperf_test.py').read())

This automatically runs:
  1. h1 (authorized) → h2 (authorized)  [should succeed]
  2. h2 (authorized) → h3 (authorized)  [should succeed]
  3. h1 (authorized) → h4 (unauthorized) [should fail]
  4. h4 (unauthorized) → h1 (authorized) [should fail]

Demonstrates access control at network level.
""")

print("\n7. macOS iperf Installation (if needed)")
print("   " + "-"*60)

# Try to find iperf
try:
    result = subprocess.run(["which", "iperf"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✅ iperf found at: {result.stdout.strip()}")
        # Try to get version
        result = subprocess.run(["iperf", "--version"], capture_output=True, text=True, timeout=2)
        if result.returncode == 0:
            print(f"   Version: {result.stdout.strip()}")
    else:
        print("❌ iperf not installed")
        print("""
Install via Homebrew:
  brew install iperf
  
Or via MacPorts:
  sudo port install iperf
  
Or compile from source:
  https://github.com/esnet/iperf
""")
except Exception as e:
    print(f"❌ Cannot check iperf: {e}")

print("\n8. Local Network Performance Test (macOS Compatible)")
print("   " + "-"*60)
print("""
Test local network speed:
  Terminal 1:
    iperf -s -p 5001
    
  Terminal 2:
    iperf -c 127.0.0.1 -p 5001 -t 5
    
Expected loopback throughput: 1-40 Gbps (very fast)
""")

print("\n9. For Linux (Mininet) Testing")
print("   " + "-"*60)
print("""
iperf is included in most Linux distributions:
  Ubuntu/Debian: apt-get install iperf
  CentOS/RHEL:   yum install iperf
  
Then in Mininet CLI:
  mininet> py exec(open('iperf_test.py').read())
""")

print("\n" + "="*70)
print("Summary")
print("="*70)
print("""
✓ macOS: Can test iperf on localhost (127.0.0.1)
✗ macOS: Cannot test across Mininet hosts (no Mininet)

✓ Linux: Full iperf testing with Mininet hosts
✓ Linux: Demonstrates access control at L4 (TCP/UDP)
✓ Linux: Can capture results for submit/documentation

Next step: Set up Linux environment for full testing
""")

print("")
