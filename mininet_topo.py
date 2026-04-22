"""Mininet Network Topology for SDN Access Control System.

Defines a simple network topology with:
- 1 OpenFlow switch (s1) managed by a Ryu SDN controller
- 3 authorized hosts (h1, h2, h3)
- 2 unauthorized hosts (h4, h5) for testing blocked access

Topology:
    h1 (authorized)
    h2 (authorized)    --- switch (s1) --- controller (Ryu)
    h3 (authorized)
    h4 (unauthorized)
    h5 (unauthorized)

Usage:
    sudo mn --custom mininet_topo.py --topo sdn_topo --controller remote
"""

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.util import dumpNodeConnections


class SDNAccessControlTopo(Topo):
    """Simple network topology for SDN access control demonstration.
    
    Creates a single OpenFlow switch with 5 hosts:
    - 3 authorized hosts (whitelisted)
    - 2 unauthorized hosts (for testing blocked access)
    """

    def build(self):
        """Build the network topology."""
        # Create a single OpenFlow switch
        s1 = self.addSwitch("s1", cls=OVSSwitch, protocols="OpenFlow13")
        
        # Create authorized hosts
        h1 = self.addHost("h1", ip="10.0.0.1")
        h2 = self.addHost("h2", ip="10.0.0.2")
        h3 = self.addHost("h3", ip="10.0.0.3")
        
        # Create unauthorized hosts (for access control testing)
        h4 = self.addHost("h4", ip="10.0.0.4")
        h5 = self.addHost("h5", ip="10.0.0.5")
        
        # Connect all hosts to the switch
        info("Connecting hosts to switch s1...\n")
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s1)
        self.addLink(h4, s1)
        self.addLink(h5, s1)


def run():
    """Create and run the Mininet network with Ryu controller.
    
    - Creates a network with the SDN access control topology
    - Connects to a remote Ryu controller (must be running first)
    - Provides interactive CLI for testing (mininet> prompts)
    
    Typical workflow:
    1. In terminal 1: ryu-manager ryu_controller.py
    2. In terminal 2: sudo python mininet_topo.py
    3. In mininet CLI: run tests and commands
    """
    # Configure logging
    setLogLevel("info")
    
    # Create network with remote Ryu controller
    info("Creating Mininet network with Ryu controller at 127.0.0.1:6633...\n")
    topo = SDNAccessControlTopo()
    net = Mininet(
        topo=topo,
        controller=lambda name: RemoteController(name, ip="127.0.0.1", port=6633),
        switch=OVSSwitch,
        build=False
    )
    
    # Build network
    net.build()
    net.start()
    
    info("\nNetwork started. Topology:\n")
    dumpNodeConnections(net.hosts)
    
    info("\n" + "="*60)
    info("SDN Access Control Network Ready")
    info("="*60)
    info("Authorized hosts: h1 (10.0.0.1), h2 (10.0.0.2), h3 (10.0.0.3)\n")
    info("Unauthorized hosts: h4 (10.0.0.4), h5 (10.0.0.5)\n")
    info("Type 'help' in mininet CLI for available commands.\n")
    info("Example commands to test access control:\n")
    info("  h1 ping h2           # Should succeed (both authorized)\n")
    info("  h1 ping h4           # Should fail (h4 unauthorized)\n")
    info("  h4 ping h1           # Should fail (h4 unauthorized)\n")
    info("="*60 + "\n")
    
    # Start interactive CLI
    CLI(net)
    
    # Cleanup
    info("\nShutting down network...\n")
    net.stop()


if __name__ == "__main__":
    run()
