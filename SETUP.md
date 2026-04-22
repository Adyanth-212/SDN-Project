"""Quick Setup Guide for SDN Access Control Project.

This guide provides step-by-step instructions for setting up and running
the project from scratch.
"""

# QUICK START GUIDE

## Option 1: Pure Python (No Extra Setup Required, Fast)

# In one terminal:
python sdn_controller.py

# In another terminal:
python sdn_demo.py

# Takes ~10 seconds, demonstrates all features


## Option 2: Mininet + Ryu (Real OpenFlow Network, Recommended)

### Installation (one-time setup)

# On Ubuntu/Debian:
sudo apt-get update
sudo apt-get install mininet openvswitch-switch python3-pip
pip3 install ryu

# On macOS (if available):
brew install mininet openvswitch ryu
# OR use Docker if native install fails

### Running the Project

# Terminal 1: Start Ryu Controller
ryu-manager ryu_controller.py

# Terminal 2: Start Mininet Network (with sudo)
sudo python3 mininet_topo.py

# Terminal 3: Start Wireshark (capture traffic)
wireshark &
# In Wireshark: Capture → Interfaces → Start on 'lo'
# Apply filter: tcp.port == 6633

# Terminal 4: Capture OpenFlow traffic
sudo tcpdump -i lo -w openflow.pcap tcp.port==6633

# In Mininet CLI (Terminal 2):
mininet> py exec(open('test_mininet.py').read())
mininet> exit

# Back in Terminal 4:
[Ctrl+C to stop capture]
wireshark openflow.pcap


### Testing Progress Checklist

[ ] Terminal 1: Ryu controller started
    Expected: "SDN Access Control App initialized"

[ ] Terminal 2: Mininet network started
    Expected: "Network started. Topology:" with host list

[ ] Terminal 2 (Mininet CLI): Ping test
    mininet> h1 ping -c 3 h2
    Expected: "0% packet loss" (authorized hosts)
    
    mininet> h1 ping -c 3 h4
    Expected: "100% packet loss" (h4 unauthorized)

[ ] Terminal 2 (Mininet CLI): Flow table display
    mininet> s1 ovs-ofctl dump-flows s1
    Expected: Multiple priority levels showing allow/drop rules

[ ] Terminal 2 (Mininet CLI): Full test suite
    mininet> py exec(open('test_mininet.py').read())
    Expected: Regression tests pass/fail as expected

[ ] Terminal 3: Wireshark shows OpenFlow traffic
    Expected: See FLOW_MOD, PACKET_IN, PACKET_OUT messages
    
[ ] Terminal 3: PCAP file saved for submission
    Expected: openflow.pcap file exists with captured data


### Troubleshooting

Issue: "sudo: ryu-manager: command not found"
Fix: pip3 install ryu (or pip install ryu)
     Check: which ryu-manager

Issue: Mininet won't start - "modprobe: FATAL: Module openvswitch not found"  
Fix: sudo apt-get install openvswitch-switch
     sudo systemctl restart openvswitch-switch

Issue: Can't capture on 'lo' interface in Wireshark
Fix: Use all interfaces: tcpdump -i any
     Or switch to specific bridge: tcpdump -i s1

Issue: "Connection refused" when Mininet tries to reach Ryu controller
Fix: Make sure Ryu controller is running in Terminal 1
     Check: ps aux | grep ryu
     Check: netstat -an | grep 6633

Issue: Ping works but flow table is empty
Fix: Run the tests to generate traffic
     mininet> py exec(open('test_mininet.py').read())

Issue: Cannot access Mininet (permission denied)
Fix: Always use 'sudo python mininet_topo.py'
     Mininet requires root/sudo access


### Files Overview

Pure Python Simulation:
- sdn_controller.py       : Central SDN controller (TCP socket)
- sdn_admin.py           : Interactive admin CLI  
- sdn_host.py            : Host simulator
- sdn_demo.py            : Automated demo script

Mininet + Ryu:
- mininet_topo.py        : Network topology definition
- ryu_controller.py      : OpenFlow controller implementation
- test_mininet.py        : Automated test suite
- iperf_test.py          : Performance testing
- wireshark_guide.py     : Wireshark usage guide

Documentation:
- README.md              : Full documentation


### File Sizes (for reference)

sdn_controller.py         ~15 KB  (Pure Python controller)
sdn_admin.py             ~7 KB   (Admin CLI)
sdn_host.py              ~3 KB   (Host simulator)
sdn_demo.py              ~5 KB   (Demo script)

mininet_topo.py          ~4 KB   (Mininet topology)
ryu_controller.py        ~14 KB  (Ryu OpenFlow controller)  
test_mininet.py          ~8 KB   (Test suite)
iperf_test.py            ~6 KB   (iperf tests)
wireshark_guide.py       ~9 KB   (Wireshark guide)

Total: ~70 KB of well-commented Python code


### Next Steps

1. Choose Option 1 (Python) or Option 2 (Mininet+Ryu)
2. Install required packages (if Option 2)
3. Run controllers and collect output/captures
4. Document results (screenshots + PCAP files)
5. Submit all code + proof of execution

Estimated time:
- Option 1: 5 minutes
- Option 2: 30 minutes (including setup)


### Getting Help

Check the README.md for:
- Detailed architecture explanation
- Full file structure documentation
- Communication protocol details
- Policy enforcement logic
- Expected output examples
