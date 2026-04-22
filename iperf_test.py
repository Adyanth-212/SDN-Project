"""iperf Performance Testing Script for SDN Network.

Demonstrates how to use iperf to measure network performance:
1. Throughput between authorized hosts (should work)
2. Throughput between authorized and unauthorized (should fail)
3. Bandwidth under different conditions
4. Generate performance metrics for documentation

Usage:
    # In Mininet CLI:
    mininet> py exec(open('iperf_test.py').read())
"""

import os
import time
import logging
import threading

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger("iperf-Tests")


def run_iperf_test(net):
    """Run iperf throughput tests on the Mininet network.
    
    Tests performance between different host pairs and collects metrics.
    
    Args:
        net (Mininet): The Mininet network object.
    """
    log.info("="*70)
    log.info("iperf Performance Testing Suite")
    log.info("="*70)
    
    # Get host references
    h1 = net.get("h1")
    h2 = net.get("h2")
    h3 = net.get("h3")
    h4 = net.get("h4")
    
    # Test 1: Authorized hosts - should have good throughput
    log.info("\n--- Test 1: Performance Between Authorized Hosts ---")
    print()
    test_iperf_pair(h1, h2, "h1 (authorized) → h2 (authorized)", should_succeed=True)
    
    # Test 2: Authorized hosts - different pair
    log.info("\n--- Test 2: Performance Between Different Authorized Hosts ---")
    print()
    test_iperf_pair(h2, h3, "h2 (authorized) → h3 (authorized)", should_succeed=True)
    
    # Test 3: Unauthorized host - should fail
    log.info("\n--- Test 3: Performance Between Authorized and Unauthorized ---")
    print()
    test_iperf_pair(h1, h4, "h1 (authorized) → h4 (unauthorized)", should_succeed=False)
    
    # Test 4: Reverse - unauthorized initiating - should fail
    log.info("\n--- Test 4: Unauthorized Host Initiating ---")
    print()
    test_iperf_pair(h4, h1, "h4 (unauthorized) → h1 (authorized)", should_succeed=False)
    
    # Summary
    log.info("\n" + "="*70)
    log.info("iperf Test Suite Completed")
    log.info("="*70)


def test_iperf_pair(src_host, dst_host, description, should_succeed=True, duration=5):
    """Run iperf test between two hosts.
    
    Sets up iperf server on destination and iperf client on source.
    Measures throughput and reports results.
    
    Args:
        src_host: Source host object.
        dst_host: Destination host object.
        description (str): Test description.
        should_succeed (bool): Expected outcome.
        duration (int): Test duration in seconds.
    """
    dst_ip = dst_host.IP()
    log.info(f"Testing: {description}")
    log.info(f"  Duration: {duration} seconds")
    
    # Start iperf server on destination
    log.info(f"  Starting iperf server on {dst_host.name} ({dst_ip})")
    dst_host.cmd(f"iperf -s -p 5001 > /tmp/{dst_host.name}_server.log 2>&1 &")
    time.sleep(1)  # Give server time to start
    
    # Run iperf client on source
    log.info(f"  Running iperf client from {src_host.name}")
    result = src_host.cmd(f"iperf -c {dst_ip} -p 5001 -t {duration}")
    
    # Kill server
    dst_host.cmd("pkill -f 'iperf -s'")
    
    # Parse results
    if "Connection refused" in result or "Cannot assign requested address" in result:
        success = False
        status = "✗ FAILED (connection refused)"
        throughput = "0 Mbps"
    elif "Mbps" in result:
        success = True
        # Extract throughput from result
        try:
            lines = result.strip().split('\n')
            last_line = lines[-1]
            if "Mbps" in last_line:
                throughput = last_line.split()[-2] + " Mbps"
            else:
                throughput = "? Mbps"
        except:
            throughput = "? Mbps"
        status = "✓ PASSED (connected)"
    else:
        success = False
        status = "✗ FAILED (no data)"
        throughput = "0 Mbps"
    
    # Verify against expectation
    if success == should_succeed:
        log.info(f"  Result: {status} (as expected)")
        log.info(f"  Throughput: {throughput}")
    else:
        log.error(f"  Result: {status} (UNEXPECTED)")
        if should_succeed:
            log.error(f"    Expected: connection should succeed but failed")
        else:
            log.error(f"    Expected: connection should fail but succeeded")
        log.info(f"  Throughput: {throughput}")


def display_iperf_info():
    """Display information about iperf usage."""
    log.info("\n" + "="*70)
    log.info("iperf - Network Performance Measurement Tool")
    log.info("="*70)
    
    log.info("\nWhat is iperf?")
    log.info("  iperf is a tool for measuring network throughput and performance")
    log.info("  between two hosts. It's essential for demonstrating:")
    log.info("  - Working network connections between authorized hosts")
    log.info("  - Blocked connections for unauthorized hosts")
    log.info("  - Network capacity and bandwidth")
    
    log.info("\nBasic iperf Usage:")
    log.info("  # Server side (destination):")
    log.info("    $ iperf -s -p 5001")
    log.info("")
    log.info("  # Client side (source):")
    log.info("    $ iperf -c <server_ip> -p 5001 -t 10")
    log.info("")
    log.info("  Key flags:")
    log.info("    -s     : Run in server mode")
    log.info("    -c IP  : Connect to server at IP")
    log.info("    -p PORT: Use specific port (default 5001)")
    log.info("    -t SEC : Test duration in seconds")
    log.info("    -b BPS : Target bandwidth (e.g., -b 10M)")
    log.info("    -P N   : Use N parallel streams")
    
    log.info("\nExpected Output Format:")
    log.info("  Server side shows:")
    log.info("    [  5] local 10.0.0.2 port 5001 connected with 10.0.0.1")
    log.info("    [ ID] Interval       Transfer     Bandwidth")
    log.info("    [  5] 0.0-10.0 sec   125 MBytes  105 Mbps")
    log.info("")
    log.info("  Client side shows similar format")
    
    log.info("\nIn Mininet Context:")
    log.info("  Host commands:")
    log.info("    mininet> h2 iperf -s -p 5001 &     # Start server on h2")
    log.info("    mininet> h1 iperf -c 10.0.0.2 -t 5 # Client from h1")
    log.info("    mininet> h4 iperf -c 10.0.0.1 -t 5 # Unauthorized - should fail")
    
    log.info("\nDocumenting Results:")
    log.info("  To capture for submission:")
    log.info("    1. Run tests and capture terminal output (screenshot/copy)")
    log.info("    2. Compare authorized vs unauthorized results")
    log.info("    3. Note the connection refused error for unauthorized hosts")
    log.info("    4. Include in README under 'Test Results' section")
    
    log.info("\n" + "="*70 + "\n")


if __name__ == "__main__":
    display_iperf_info()
    log.info("To run iperf tests in Mininet CLI:")
    log.info("  mininet> py exec(open('iperf_test.py').read())")
