#!/bin/bash
# Run script: Activate venv and run components

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ venv not found. Run ./setup_venv.sh first"
    exit 1
fi

# Activate venv
source venv/bin/activate

echo "✅ Virtual environment activated"
echo ""
echo "Available commands:"
echo ""
echo "1️⃣  Start Ryu Controller:"
echo "   ryu-manager ryu_controller.py"
echo ""
echo "2️⃣  Run Mininet (requires Linux + sudo):"
echo "   sudo python3 mininet_topo.py"
echo ""
echo "3️⃣  View Wireshark guide:"
echo "   python3 wireshark_guide.py"
echo ""
echo "Current venv Python:"
which python3
echo ""
