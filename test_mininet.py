"""Automated Testing Script for Mininet SDN Network.

Runs automated tests on the Mininet network to demonstrate:
1. Authorized hosts can communicate (allowed traffic)
2. Unauthorized hosts are blocked (denied traffic)
3. Access control policies are enforced
4. Flow rules are installed correctly

Usage:
    # In mininet CLI:
    mininet> py exec(open('test_mininet.py').read())
    
Or run standalone:
    python test_mininet.py <mininet_path> (if available)
"""

import os
import sys
import time
from subprocess import call, run, PIPE, Popen
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger("Test-Suite")


def run_test_suite(net):
    """Run automated tests on the Mininet network.
    
    Tests all major access control features:
    1. Authorized host pairs - should ping successfully
    2. Unauthorized hosts - should be blocked
    3. Cross-authorization tests
    4. Display flow table
    
    Args:
        net (Mininet): The Mininet network object.
    """
    log.info("="*60)
    log.info("Starting SDN Access Control Test Suite")
    log.info("="*60)
    
    # Get host references
    h1 = net.get("h1")
    h2 = net.get("h2")
    h3 = net.get("h3")
    h4 = net.get("h4")
    h5 = net.get("h5")
    s1 = net.get("s1")
    
    # Test 1: Authorized hosts can ping each other
    log.info("\n--- Test 1: Authorized Hosts Communication ---")
    print()
    test_ping("h1 -> h2 (authorized)", h1, h2, should_succeed=True)
    test_ping("h2 -> h3 (authorized)", h2, h3, should_succeed=True)
    test_ping("h1 -> h3 (authorized)", h1, h3, should_succeed=True)
    
    # Test 2: Unauthorized hosts are blocked
    log.info("\n--- Test 2: Unauthorized Hosts Blocked ---")
    print()
    test_ping("h4 -> h1 (h4 unauthorized)", h4, h1, should_succeed=False)
    test_ping("h1 -> h4 (h4 unauthorized)", h1, h4, should_succeed=False)
    test_ping("h5 -> h2 (h5 unauthorized)", h5, h2, should_succeed=False)
    
    # Test 3: Intra-unauthorized communication (both blocked)
    log.info("\n--- Test 3: Intra-Unauthorized Communication ---")
    print()
    test_ping("h4 -> h5 (both unauthorized)", h4, h5, should_succeed=False)
    
    # Test 4: Display flow table
    log.info("\n--- Test 4: Flow Table from Switch ---")
    print()
    log.info("Dumping flow table from switch s1...")
    result = s1.cmd("ovs-ofctl dump-flows s1")
    print(result)
    
    # Summary
    log.info("\n" + "="*60)
    log.info("Test Suite Completed")
    log.info("="*60)


def test_ping(description, src_host, dst_host, should_succeed=True):
    """Test ping between two hosts.
    
    Args:
        description (str): Test description.
        src_host: Source host object.
        dst_host: Destination host object.
        should_succeed (bool): Expected outcome.
    """
    dst_ip = dst_host.IP()
    log.info("Testing: %s", description)
    
    # Run ping with timeout
    result = src_host.cmd(f"timeout 2 ping -c 1 {dst_ip}")
    
    # Check result
    if "1 received" in result or "100% packet loss" not in result:
        success = True
        status = "✓ PASSED"
    else:
        success = False
        status = "✗ FAILED"
    
    # Verify against expectation
    if success == should_succeed:
        log.info("  Result: %s (as expected) - Ping OK", status)
    else:
        log.error("  Result: %s (UNEXPECTED) - Ping failed", status)
        if should_succeed:
            log.error("    Expected: ping should succeed but got no response")
        else:
            log.error("    Expected: ping should fail but got response")


def display_topology_summary():
    """Display summary of network topology and hosts."""
    log.info("\n" + "="*60)
    log.info("Network Topology Summary")
    log.info("="*60)
    log.info("\nTopology:")
    log.info("  - 1 OpenFlow Switch (s1) managed by Ryu controller")
    log.info("  - 5 Hosts connected to switch s1")
    log.info("\nAuthorized Hosts (whitelisted):")
    log.info("  - h1 (10.0.0.1) - MAC: 00:00:00:00:00:01")
    log.info("  - h2 (10.0.0.2) - MAC: 00:00:00:00:00:02")
    log.info("  - h3 (10.0.0.3) - MAC: 00:00:00:00:00:03")
    log.info("\nUnauthorized Hosts (for testing):")
    log.info("  - h4 (10.0.0.4) - MAC: 00:00:00:00:00:04")
    log.info("  - h5 (10.0.0.5) - MAC: 00:00:00:00:00:05")
    log.info("\nController:")
    log.info("  - Ryu SDN Controller @ 127.0.0.1:6633")
    log.info("  - Protocol: OpenFlow 1.3")
    log.info("="*60 + "\n")


if __name__ == "__main__":
    display_topology_summary()
    log.info("Note: Run this script from within mininet CLI:")
    log.info("  mininet> py exec(open('test_mininet.py').read())")
