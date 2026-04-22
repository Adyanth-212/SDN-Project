#!/bin/bash
# Setup script: Create venv and install all dependencies

echo "Creating Python virtual environment..."
python3 -m venv venv

echo "Activating venv..."
source venv/bin/activate

echo "Installing dependencies..."
pip install --upgrade pip setuptools wheel

# Try installing Ryu (may fail on Python 3.14+)
echo "Installing Ryu OpenFlow framework..."
pip install ryu 2>/dev/null || {
    echo "⚠️  Ryu installation failed (likely Python version incompatibility)"
    echo "   Ryu requires Python < 3.14"
    echo "   For production: Use Linux with Python 3.11 or earlier"
}

# For Mininet testing (optional - requires Linux)
echo "Installing Mininet (testing framework)..."
pip install mininet 2>/dev/null || echo "⚠️  Mininet not available on this system"

# Additional useful packages
pip install scapy netaddr

echo ""
echo "✅ Virtual environment setup complete!"
echo ""
echo "Installed packages:"
pip list | grep -E "mininet|scapy|netaddr" || echo "  (check output above)"
echo ""
echo "To activate the venv in future sessions:"
echo "  source venv/bin/activate"
echo ""
echo "To deactivate:"
echo "  deactivate"
echo ""
