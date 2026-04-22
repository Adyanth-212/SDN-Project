#!/bin/bash
# iperf Performance Testing on macOS with Wireshark Capture

set -e

cat << 'EOF'
╔════════════════════════════════════════════════════════════════════╗
║        iperf Performance Test + Wireshark Capture (macOS)         ║
╚════════════════════════════════════════════════════════════════════╝

This script will:
  1. Start iperf server on localhost:5001
  2. Start tcpdump capture (port 5001 traffic)
  3. Run iperf client test (localhost → localhost)
  4. Stop capture and save PCAP file
  5. Show results in Wireshark

EOF

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PCAP_FILE="$PROJECT_DIR/iperf_capture.pcap"
LOG_FILE="$PROJECT_DIR/iperf_results.txt"

echo "📁 Project directory: $PROJECT_DIR"
echo "💾 PCAP file will be saved to: $PCAP_FILE"
echo ""

# Check if iperf is installed
if ! command -v iperf &> /dev/null; then
    echo "❌ iperf not found. Installing via Homebrew..."
    brew install iperf3
fi

echo "✅ iperf found at: $(which iperf3)"
echo ""

# Kill any existing iperf processes
pkill -f "iperf3 -s" 2>/dev/null || true
sleep 1

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 1: Starting iperf server on port 5001..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
iperf3 -s -p 5001 -D
sleep 2
echo "✅ iperf server started (PID: $(pgrep -f 'iperf3 -s'))"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 2: Starting tcpdump capture on port 5001..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Note: You may need to enter your password for tcpdump"
rm -f "$PCAP_FILE"
sudo tcpdump -i lo -w "$PCAP_FILE" "tcp port 5001" -q &
TCPDUMP_PID=$!
sleep 2
echo "✅ tcpdump started (PID: $TCPDUMP_PID, capturing to $PCAP_FILE)"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 3: Running iperf client test (5 second duration)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
sleep 1
iperf3 -c 127.0.0.1 -p 5001 -t 5 -J | tee "$LOG_FILE"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 4: Stopping capture..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
sleep 1
sudo kill $TCPDUMP_PID 2>/dev/null || true
sleep 1
echo "✅ tcpdump stopped"
echo ""

# Show capture stats
if [ -f "$PCAP_FILE" ]; then
    PCAP_SIZE=$(ls -lh "$PCAP_FILE" | awk '{print $5}')
    echo "💾 PCAP file created: $PCAP_FILE ($PCAP_SIZE)"
else
    echo "❌ PCAP file not created"
fi
echo ""

# Stop iperf server
pkill -f "iperf3 -s" 2>/dev/null || true
echo "✅ iperf server stopped"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 5: Extract iperf results..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ -f "$LOG_FILE" ]; then
    echo "📊 Results from: $LOG_FILE"
    echo ""
    # Extract key metrics using Python
    python3 << 'PYEOF'
import json
import os
import sys

log_file = os.path.expanduser("~/SDN-Project/iperf_results.txt")
if os.path.exists(log_file):
    try:
        with open(log_file, 'r') as f:
            data = json.load(f)
        
        # Extract summary
        if 'end' in data and 'sum_received' in data['end']:
            summary = data['end']['sum_received']
            print(f"  Bits Sent:       {summary.get('bits_per_second', 'N/A'):,} bits/sec")
            print(f"  Total Bytes:     {summary.get('bytes', 0):,} bytes")
            print(f"  Duration:        {summary.get('seconds', 'N/A')} seconds")
            print(f"  Retransmits:     {summary.get('retransmits', 0)}")
    except Exception as e:
        print(f"  (JSON parse result - see {log_file} for details)")
else:
    print("  (results file not found)")
PYEOF
else
    echo "  (no results file)"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "STEP 6: Opening Wireshark for analysis..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -f "$PCAP_FILE" ]; then
    echo "📊 Launching Wireshark with captured traffic..."
    echo ""
    echo "   In Wireshark:"
    echo "   ✓ Packets show TCP port 5001 traffic"
    echo "   ✓ Sequence numbers and ACKs visible"
    echo "   ✓ Statistics → TCP Stream shows throughput"
    echo "   ✓ Right-click packet → Follow TCP Stream for flow details"
    echo ""
    
    # Open Wireshark
    if command -v wireshark &> /dev/null; then
        open -a Wireshark "$PCAP_FILE" &
        echo "✅ Wireshark opened"
    else
        echo "⚠️  Wireshark not found at /Applications/Wireshark.app"
        echo "   You can open manually: open -a Wireshark '$PCAP_FILE'"
    fi
else
    echo "❌ No PCAP file to analyze"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                         Test Complete!                            ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Files generated:"
echo "   PCAP:    $PCAP_FILE (for Wireshark analysis)"
echo "   Results: $LOG_FILE (iperf JSON output)"
echo ""
