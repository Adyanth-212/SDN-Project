#!/bin/bash
# Quick start guide for macOS

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║       SDN Access Control System - Quick Start Guide            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Run setup first:"
    echo "   bash setup_venv.sh"
    echo ""
    exit 1
fi

echo "✅ Virtual environment found"
echo ""

# Activate venv
source venv/bin/activate

echo "✅ Venv activated"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Running SDN Demo (macOS/Python 3.14 compatible)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

python3 demo.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📚 Next Steps"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "For macOS (current system - Python 3.14):"
echo "  ✓ Demo runs successfully"
echo "  ✗ Real Mininet network cannot run (requires Linux)"
echo "  ✗ Real Ryu controller cannot run (requires Python < 3.14)"
echo ""
echo "For Linux (production setup - RECOMMENDED):"
echo "  1. Install Python 3.11:"
echo "     sudo apt-get install python3.11 python3.11-venv"
echo ""
echo "  2. Create venv with Python 3.11:"
echo "     python3.11 -m venv venv"
echo "     source venv/bin/activate"
echo "     pip install ryu"
echo ""
echo "  3. Start real Mininet + Ryu network:"
echo "     Terminal 1: ryu-manager ryu_controller.py"
echo "     Terminal 2: sudo python3 mininet_topo.py"
echo "     Terminal 3: sudo tcpdump -i lo -w openflow.pcap tcp.port==6633"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "ℹ️  To deactivate venv:"
echo "   deactivate"
echo ""
