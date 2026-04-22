"""Wireshark Capture and Analysis Script for SDN Network.

Demonstrates how to capture and analyze network traffic using Wireshark:
1. Capture OpenFlow protocol messages between controller and switch
2. Capture IP traffic between hosts
3. Generate test traffic to capture
4. Analyze access control decisions

Usage:
    # Terminal 1: Start Wireshark (GUI)
    wireshark &
    
    # Terminal 2: Run this script
    sudo python wireshark_capture.py
    
    # Terminal 3: Start Ryu controller
    ryu-manager ryu_controller.py
    
    # Terminal 4: Start Mininet
    sudo python mininet_topo.py
    
    # In Mininet CLI: Run tests
    mininet> py exec(open('test_mininet.py').read())
"""

import os
import sys
import time
import subprocess
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger("Wireshark-Capture")


class WiresharkCapture:
    """Helper class for capturing network traffic with Wireshark/tcpdump."""
    
    def __init__(self, output_dir="./captures"):
        """Initialize capture helper.
        
        Args:
            output_dir (str): Directory to save capture files.
        """
        self.output_dir = output_dir
        self.capture_processes = {}
        
        # Create output directory
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            log.info(f"Created capture directory: {output_dir}")
    
    def start_capture(self, interface="lo", name="capture", duration=None):
        """Start tcpdump packet capture on specified interface.
        
        Args:
            interface (str): Network interface to capture on (e.g., 's1', 'lo').
            name (str): Name for the capture file.
            duration (int): Capture duration in seconds (None = unlimited).
            
        Returns:
            str: Path to capture file.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(self.output_dir, f"{name}_{timestamp}.pcap")
        
        cmd = ["sudo", "tcpdump", "-i", interface, "-w", output_file, "-U"]
        
        if duration:
            cmd = ["sudo", "timeout", str(duration)] + cmd
        
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.capture_processes[name] = proc
            log.info(f"Started capture on {interface} -> {output_file}")
            return output_file
        except Exception as e:
            log.error(f"Failed to start capture: {e}")
            return None
    
    def stop_capture(self, name):
        """Stop a running capture.
        
        Args:
            name (str): Name of the capture to stop.
        """
        if name in self.capture_processes:
            proc = self.capture_processes[name]
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            log.info(f"Stopped capture: {name}")
            del self.capture_processes[name]
    
    def list_captures(self):
        """List all captured files."""
        log.info("\nCaptured files:")
        if os.path.exists(self.output_dir):
            for fname in os.listdir(self.output_dir):
                fpath = os.path.join(self.output_dir, fname)
                size = os.path.getsize(fpath)
                log.info(f"  {fname} ({size} bytes)")


def demonstrate_wireshark_usage():
    """Demonstrate how to use Wireshark for analyzing SDN traffic."""
    log.info("\n" + "="*70)
    log.info("Wireshark Capture Guide for SDN Network")
    log.info("="*70)
    
    log.info("\n1. CAPTURING OpenFlow Protocol Traffic (Controller ↔ Switch)")
    log.info("   " + "-"*60)
    log.info("   To capture OpenFlow messages on localhost:")
    log.info("     $ sudo tcpdump -i lo -w openflow.pcap tcp.port==6633")
    log.info("")
    log.info("   This captures all traffic on port 6633 (OpenFlow default)")
    log.info("   between the Ryu controller and OVS switch.")
    log.info("")
    log.info("   What you'll see in Wireshark:")
    log.info("   - TCP handshake (SYN, SYN-ACK, ACK)")
    log.info("   - OpenFlow HELLO messages (version negotiation)")
    log.info("   - FEATURES_REQUEST / FEATURES_REPLY")
    log.info("   - FLOW_MOD messages (flow rule installation)")
    log.info("   - PACKET_IN / PACKET_OUT messages (packet forwarding)")
    
    log.info("\n2. CAPTURING Host-to-Host Traffic")
    log.info("   " + "-"*60)
    log.info("   To capture traffic within Mininet:")
    log.info("     $ sudo tcpdump -i any 'icmp or arp' -w hosts.pcap")
    log.info("")
    log.info("   This captures ICMP (ping) and ARP traffic between hosts.")
    log.info("")
    log.info("   What to look for:")
    log.info("   - ARP requests: Host asking 'who has IP X.X.X.X?'")
    log.info("   - ICMP Echo Request: Ping from source host")
    log.info("   - ICMP Echo Reply: Response from destination host")
    log.info("   - Blocked packets: Will NOT appear if access denied")
    
    log.info("\n3. CAPTURING ALL TRAFFIC (Combined View)")
    log.info("   " + "-"*60)
    log.info("   To capture everything:")
    log.info("     $ sudo tcpdump -i any -w all_traffic.pcap")
    log.info("")
    log.info("   Then in Wireshark, filter by:")
    log.info("   - OpenFlow: tcp.port == 6633")
    log.info("   - ICMP/Ping: icmp")
    log.info("   - ARP: arp")
    log.info("   - Specific host: ip.addr == 10.0.0.1")
    
    log.info("\n4. ANALYZING CAPTURED FILES IN WIRESHARK")
    log.info("   " + "-"*60)
    log.info("   Open captured file:")
    log.info("     $ wireshark openflow.pcap")
    log.info("")
    log.info("   Key statistics to check:")
    log.info("   - Statistics → Endpoints: Shows all hosts communicating")
    log.info("   - Statistics → Protocol Hierarchy: Breaks down packet types")
    log.info("   - Flow Graph: Visualizes packet sequence flow")
    
    log.info("\n5. EXPECTED BEHAVIOR IN WIRESHARK")
    log.info("   " + "-"*60)
    log.info("   Authorized hosts (h1 → h2):")
    log.info("   ✓ ICMP requests/replies visible")
    log.info("   ✓ Switch forwards packets normally")
    log.info("   ✓ Flow rule installed (visible in FLOW_MOD)")
    log.info("")
    log.info("   Unauthorized host (h4 → h1):")
    log.info("   ✗ ICMP requests visible (sent from h4)")
    log.info("   ✗ NO replies (switch drops due to denied flow rule)")
    log.info("   ✓ FLOW_MOD shows DROP action for h4 traffic")
    
    log.info("\n6. TROUBLESHOOTING WITH WIRESHARK")
    log.info("   " + "-"*60)
    log.info("   No OpenFlow traffic visible?")
    log.info("   - Check if controller is running: ps aux | grep ryu")
    log.info("   - Check if switch connected: ryu-manager logs")
    log.info("   - Verify port: netstat -an | grep 6633")
    log.info("")
    log.info("   Ping not working between authorized hosts?")
    log.info("   - Check for flow rules: ovs-ofctl dump-flows br0")
    log.info("   - Look for DROP actions in flow table")
    log.info("   - Check controller logs for errors")
    
    log.info("\n" + "="*70 + "\n")


def script_workflow():
    """Show the complete workflow for testing."""
    log.info("\n" + "="*70)
    log.info("Complete Testing Workflow")
    log.info("="*70)
    
    log.info("\nStep 1: Terminal 1 - Start Ryu Controller")
    log.info("  $ ryu-manager ryu_controller.py")
    log.info("  Expected output: 'SDN Access Control App initialized'")
    
    log.info("\nStep 2: Terminal 2 - Start Wireshark")
    log.info("  $ wireshark &")
    log.info("")
    log.info("  In Wireshark:")
    log.info("  - Capture → Interfaces → Start on 'lo' (localhost)")
    log.info("  - OR: Capture → Options → eth0 (if using bridge)")
    
    log.info("\nStep 3: Terminal 3 - Start Mininet Network")
    log.info("  $ sudo python mininet_topo.py")
    log.info("  Expected output: 'Network started. Topology: [hosts] [switch]'")
    
    log.info("\nStep 4: Terminal 4 (Mininet CLI) - Run Tests")
    log.info("  mininet> py exec(open('test_mininet.py').read())")
    log.info("")
    log.info("  This will:")
    log.info("  - Test authorized host communication (should succeed)")
    log.info("  - Test unauthorized host communication (should fail)")
    log.info("  - Display flow table on switch")
    
    log.info("\nStep 5: Back to Wireshark - Analyze")
    log.info("  - Watch packets flow in real-time")
    log.info("  - Apply filters to zoom in on specific traffic")
    log.info("  - Export captures for documentation")
    
    log.info("\nStep 6: Generate Test Report")
    log.info("  - File → Export Packet Dissections → As CSV")
    log.info("  - Screenshot key findings")
    log.info("  - Save for submission")
    
    log.info("\n" + "="*70)


if __name__ == "__main__":
    demonstrate_wireshark_usage()
    script_workflow()
    
    log.info("\nTo actually start captures, use:")
    log.info("  sudo tcpdump -i lo -w openflow.pcap tcp.port==6633")
    log.info("  OR use the WiresharkCapture class in your test scripts")
