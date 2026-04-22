#!/bin/bash
# Simple iperf Performance Test on macOS

cat << 'EOF'
╔════════════════════════════════════════════════════════════════════╗
║        iperf Performance Test (macOS - No Sudo Required)          ║
╚════════════════════════════════════════════════════════════════════╝

Testing network throughput on localhost...

EOF

# Check if iperf3 is installed
if ! command -v iperf3 &> /dev/null; then
    echo "Installing iperf3..."
    brew install iperf3
fi

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
RESULTS_FILE="$PROJECT_DIR/iperf_results.json"

# Kill any existing iperf processes
pkill -f "iperf3 -s" 2>/dev/null || true
sleep 1

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Starting iperf3 server on port 5001..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
iperf3 -s -p 5001 -D
sleep 2
echo "✅ Server started"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Running iperf3 client test (10 second duration)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run iperf3 with JSON output
iperf3 -c 127.0.0.1 -p 5001 -t 10 -J > "$RESULTS_FILE"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Stop server
pkill -f "iperf3 -s" 2>/dev/null || true

echo ""
echo "📊 Results Summary:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

python3 << 'PYEOF'
import json
import os

results_file = os.path.expanduser("~/SDN-Project/iperf_results.json")

if os.path.exists(results_file):
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    if 'end' in data:
        summary = data['end']['sum_sent']
        bits_per_sec = summary.get('bits_per_second', 0)
        bytes_total = summary.get('bytes', 0)
        seconds = summary.get('seconds', 0)
        
        # Convert bits/sec to Gbps or Mbps
        if bits_per_sec > 1e9:
            throughput = bits_per_sec / 1e9
            units = "Gbps"
        else:
            throughput = bits_per_sec / 1e6
            units = "Mbps"
        
        print(f"  Throughput:   {throughput:.2f} {units}")
        print(f"  Total Data:   {bytes_total / (1024*1024):.2f} MB")
        print(f"  Duration:     {seconds:.1f} seconds")
        print(f"  Connection:   ✅ SUCCESS")
else:
    print("  (Results file not found)")

PYEOF

echo ""
echo "📁 Full results saved to: $RESULTS_FILE"
echo ""
echo "To view detailed output:"
echo "  cat $RESULTS_FILE | python3 -m json.tool"
echo ""
