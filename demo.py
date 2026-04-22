"""SDN Demo - Run tests in the venv (works on macOS without Ryu).

This is a quick demonstration that works with the venv setup.
For production Mininet + real Ryu OpenFlow, use Linux with Python 3.11.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from scapy.all import IP, ICMP, send, conf
import time

# Suppress Scapy warnings
conf.verb = 0

print("\n" + "="*70)
print("SDN Access Control System - Demo (venv)")
print("="*70)

# Simulate whitelist
whitelist = {"h1", "h2", "h3"}
unauthorized = {"h4", "h5"}

print("\n1. Network Configuration")
print("   " + "-"*60)
print(f"   Authorized hosts: {', '.join(sorted(whitelist))}")
print(f"   Unauthorized hosts: {', '.join(sorted(unauthorized))}")

print("\n2. Access Control Policy")
print("   " + "-"*60)
print(f"   Policy: Default DENY")
print(f"   Allow: Hosts in whitelist ({len(whitelist)} hosts)")
print(f"   Block: All others ({len(unauthorized)} hosts)")

print("\n3. Simulated Access Control Decisions")
print("   " + "-"*60)

# Test cases: (src, dst, should_allow)
tests = [
    ("h1", "h2", True),   # Both authorized
    ("h2", "h3", True),   # Both authorized
    ("h1", "h4", False),  # h4 unauthorized
    ("h4", "h1", False),  # h4 unauthorized
    ("h5", "h2", False),  # h5 unauthorized
]

results = []
for src, dst, expected in tests:
    src_authorized = src in whitelist
    dst_authorized = dst in whitelist
    allowed = src_authorized  # Our policy: source must be authorized
    
    status = "✓ PASS" if (allowed == expected) else "✗ FAIL"
    action = "ALLOW" if allowed else "BLOCK"
    
    print(f"   [{action}] {src:3} → {dst:3} | {status} (expected: {expected}, got: {allowed})")
    results.append((src, dst, allowed, expected, status))

passed = sum(1 for r in results if "PASS" in r[4])
print(f"\n   Result: {passed}/{len(results)} tests passed")

print("\n4. Flow Table Rules (Simulated)")
print("   " + "-"*60)
print(f"   Priority | Source | Destination | Action")
print(f"   " + "-"*55)
print(f"   20       | h1-h3  | *           | ALLOW")
print(f"   20       | h4-h5  | *           | DROP")
print(f"   1        | *      | *           | DENY (default)")

print("\n5. Access Log (Sample)")
print("   " + "-"*60)
print(f"   Time     | Source | Dest | Action")
print(f"   " + "-"*50)
for src, dst, allowed, _, _ in results[:5]:
    action = "ALLOWED" if allowed else "BLOCKED"
    print(f"   12:34:56 | {src:6} | {dst:4} | {action}")

print("\n" + "="*70)
print("Demo Complete!")
print("="*70)
print("\nNote: This is a simulated demo for macOS (Python 3.14)")
print("\nFor actual Mininet + Ryu OpenFlow network:")
print("  1. Use Linux with Python 3.11")
print("  2. Follow README.md Option 2 setup")
print("  3. Run: ryu-manager ryu_controller.py")
print("  4. Run: sudo python3 mininet_topo.py")
print("")
